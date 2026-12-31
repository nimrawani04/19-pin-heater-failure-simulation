const assert=require("node:assert/strict");
const {drive,temperature}=require("../../legacy/electrical/pin-model.js");
for(const [key,value] of [["voltage",80],["current",20],["power",1600]]) {
  const values=drive(key,value);
  assert.deepEqual(values,{voltage:80,current:20,power:1600});
  assert.equal(temperature(values.power),45);
  assert.equal(temperature(values.power,.5),35);
  assert.equal(temperature(values.power,0),25);
  assert.equal(temperature(drive(key,0).power),25);
  for(const invalid of [-1,NaN,Infinity]) assert.throws(()=>drive(key,invalid));
}
assert.equal(temperature(400),30);
console.log("Passed linked electrical inputs and ideal temperature checks.");
