'use strict';
function b64(b){var B=Java.use('android.util.Base64');return B.encodeToString(b,2);}
function hex(b){var s='';for(var i=0;i<b.length;i++){s+=('0'+(b[i]&0xff).toString(16)).slice(-2);}return s;}
function toStr(b){try{return Java.use('java.lang.String').$new(b,'UTF-8');}catch(e){return '<bin>';}}
var seen={};
function once(k){if(seen[k])return false;seen[k]=1;return true;}

Java.perform(function(){
    send({tag:"READY2"});
    try{
        var SKS=Java.use('javax.crypto.spec.SecretKeySpec');
        SKS.$init.overload('[B','java.lang.String').implementation=function(k,a){
            try{var h=hex(k);if(once('SKS'+h))send({tag:"KEY",alg:a,len:k.length,hex:h,utf8:toStr(k)});}catch(e){}
            return this.$init(k,a);
        };
    }catch(e){}
    try{
        var IPS=Java.use('javax.crypto.spec.IvParameterSpec');
        IPS.$init.overload('[B').implementation=function(iv){
            try{var h=hex(iv);if(once('IV'+h))send({tag:"IV",hex:h,utf8:toStr(iv)});}catch(e){}
            return this.$init(iv);
        };
        IPS.$init.overload('[B','int','int').implementation=function(iv,o,l){
            try{var h=hex(iv);if(once('IV2'+h+o+l))send({tag:"IV",hex:h,off:o,len:l,utf8:toStr(iv)});}catch(e){}
            return this.$init(iv,o,l);
        };
    }catch(e){}
    try{
        var Cipher=Java.use('javax.crypto.Cipher');
        Cipher.doFinal.overload('[B').implementation=function(inp){
            var out=this.doFinal(inp);
            try{var alg=this.getAlgorithm();if(alg&&alg.toUpperCase().indexOf('AES')>=0){
                var key='CI'+alg+hex(inp).slice(0,32)+(out?hex(out).slice(0,32):'');
                if(once(key))send({tag:"CIPHER",alg:alg,inUtf8:toStr(inp),inHex:hex(inp),outHex:out?hex(out):null});
            }}catch(e){}
            return out;
        };
    }catch(e){}
    try{
        var MD=Java.use('java.security.MessageDigest');
        MD.digest.overload('[B').implementation=function(d){
            var r=this.digest(d);
            try{if(this.getAlgorithm().toUpperCase().indexOf('MD5')>=0){var s=toStr(d);
                if(once('MD5'+s.slice(0,40)+s.length))send({tag:"MD5",inUtf8:s,inLen:d.length,out:hex(r)});}}catch(e){}
            return r;
        };
    }catch(e){}
    try{
        var Mac=Java.use('javax.crypto.Mac');
        Mac.doFinal.overload('[B').implementation=function(d){
            var r=this.doFinal(d);
            try{var s=toStr(d);if(once('MAC'+this.getAlgorithm()+s.slice(0,40)))send({tag:"HMAC",alg:this.getAlgorithm(),inUtf8:s,out:hex(r)});}catch(e){}
            return r;
        };
    }catch(e){}
});
