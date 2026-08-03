'use strict';
function hex(b){var s='';for(var i=0;i<b.length;i++){s+=('0'+(b[i]&0xff).toString(16)).slice(-2);}return s;}
function toStr(b){try{return Java.use('java.lang.String').$new(b,'UTF-8');}catch(e){return '<bin>';}}
var seen={};function once(k){if(seen[k])return false;seen[k]=1;return true;}
Java.perform(function(){
    send({tag:"READY"});
    try{
        var SKS=Java.use('javax.crypto.spec.SecretKeySpec');
        SKS.$init.overload('[B','java.lang.String').implementation=function(k,a){
            try{var h=hex(k);if(once('K'+h))send({tag:"KEY",alg:a,len:k.length,hex:h,utf8:toStr(k)});}catch(e){}
            return this.$init(k,a);
        };
    }catch(e){}
    try{
        var IPS=Java.use('javax.crypto.spec.IvParameterSpec');
        IPS.$init.overload('[B').implementation=function(iv){
            try{var h=hex(iv);if(once('I'+h))send({tag:"IV",hex:h,utf8:toStr(iv)});}catch(e){}
            return this.$init(iv);
        };
        IPS.$init.overload('[B','int','int').implementation=function(iv,o,l){
            try{var h=hex(iv);if(once('I2'+h))send({tag:"IV",hex:h,off:o,len:l,utf8:toStr(iv)});}catch(e){}
            return this.$init(iv,o,l);
        };
    }catch(e){}
    try{
        var MD=Java.use('java.security.MessageDigest');
        MD.digest.overload('[B').implementation=function(d){
            var r=this.digest(d);
            try{if(this.getAlgorithm().toUpperCase().indexOf('MD5')>=0){var s=toStr(d);
                if(s&&s.length>16&&once('M'+s.slice(0,50)))send({tag:"MD5",inUtf8:s,inLen:d.length,out:hex(r)});}}catch(e){}
            return r;
        };
    }catch(e){}
    try{
        var Mac=Java.use('javax.crypto.Mac');
        Mac.doFinal.overload('[B').implementation=function(d){
            var r=this.doFinal(d);
            try{var s=toStr(d);if(once('H'+s.slice(0,50)))send({tag:"HMAC",alg:this.getAlgorithm(),inUtf8:s,out:hex(r)});}catch(e){}
            return r;
        };
    }catch(e){}
});
