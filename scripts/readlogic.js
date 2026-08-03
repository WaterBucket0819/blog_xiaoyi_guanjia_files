'use strict';
Java.perform(function(){
    send({tag:"READY"});
    function rd(cls, fields){
        var out={};
        try{
            var C=Java.use(cls);
            for(var i=0;i<fields.length;i++){
                try{ var v=C[fields[i]].value; out[fields[i]]= v?v.toString():null; }
                catch(e){ out[fields[i]]="ERR:"+e; }
            }
        }catch(e){ out["_class"]="ERR:"+e; }
        return out;
    }
    var got={};
    got["Logic"]=rd('com.yueme.itvhome.logic.Logic',
        ["JIAJU_AESKEY","JIAJU_PARTNERID","JIAJU_PARTNERSECRET","THIRDPLATFORM_AESKEY",
         "appid21CN","appSecret21CN","JIAJU_APPID","JIAJU_APPKEY"]);
    send({tag:"LOGIC", data:got});
});
