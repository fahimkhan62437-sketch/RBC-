const fs=require('fs');
const {execFileSync}=require('child_process');
const html=fs.readFileSync('www/index.html','utf8');
if(!html.includes('<script>')||!html.includes('</script>')) throw new Error('Inline application script is missing');
const js=html.slice(html.indexOf('<script>')+8,html.lastIndexOf('</script>'));
fs.writeFileSync('/tmp/rbc-inline-build-check.js',js);
execFileSync(process.execPath,['--check','/tmp/rbc-inline-build-check.js'],{stdio:'inherit'});
JSON.parse(fs.readFileSync('database.rules.json','utf8'));
console.log('RBC static validation passed');
