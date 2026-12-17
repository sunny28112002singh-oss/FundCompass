const fs=require('node:fs'),F=require('../assets/core.js');
const next=F.validate(JSON.parse(fs.readFileSync(process.argv[2],'utf8')));
if(process.argv[3]&&fs.existsSync(process.argv[3])){const old=F.validate(JSON.parse(fs.readFileSync(process.argv[3],'utf8')));if(next.asOf<old.asOf||next.aumAsOf<old.aumAsOf||next.schemes.length<old.schemes.length*.9||next.schemes.filter(x=>x.aum).length<old.schemes.filter(x=>x.aum).length*.9)throw Error('Snapshot regression; retain prior data');if(old.benchmarkSource&&!next.benchmarkSource)throw Error('Authorized TRI feed disappeared');}
console.log('Validated',next.schemes.length,'schemes',next.asOf,next.aumAsOf);
