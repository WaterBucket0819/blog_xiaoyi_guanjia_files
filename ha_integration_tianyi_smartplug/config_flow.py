"""配置流程：输入 access_token 与 iot_account，自动接入已知插座。"""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import TianyiApiError, TianyiAuthError, TianyiCloud
from .const import (
    CONF_ACCESS_TOKEN,
    CONF_IOT_ACCOUNT,
    DOMAIN,
    KNOWN_DEVICES,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_ACCESS_TOKEN): str,
        vol.Required(CONF_IOT_ACCOUNT): str,
    }
)


class TianyiConfigFlow(ConfigFlow, domain=DOMAIN):
    """处理配置。"""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            session = async_get_clientsession(self.hass)
            client = TianyiCloud(
                session,
                user_input[CONF_ACCESS_TOKEN],
                user_input[CONF_IOT_ACCOUNT],
            )
            try:
                await client.async_validate(KNOWN_DEVICES[0]["id"])
            except TianyiAuthError:
                errors["base"] = "invalid_auth"
            except TianyiApiError:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("配置校验异常")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(user_input[CONF_IOT_ACCOUNT])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="天翼智能插座",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_SCHEMA, errors=errors
        )

    async def async_step_reauth(
        self, entry_data: dict[str, Any]
    ) -> ConfigFlowResult:
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            session = async_get_clientsession(self.hass)
            client = TianyiCloud(
                session,
                user_input[CONF_ACCESS_TOKEN],
                entry.data[CONF_IOT_ACCOUNT],
            )
            try:
                await client.async_validate(KNOWN_DEVICES[0]["id"])
            except TianyiAuthError:
                errors["base"] = "invalid_auth"
            except Exception:  # noqa: BLE001
                errors["base"] = "cannot_connect"
            else:
                return self.async_update_reload_and_abort(
                    entry, data={**entry.data, **user_input}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_ACCESS_TOKEN): str}),
            errors=errors,
        )
