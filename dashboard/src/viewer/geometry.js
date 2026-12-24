// NACIE-UP drawing coordinates in mm, looking down from the outlet.
// x goes right, y down the page, z up the bundle from the start of heating.
(function () {
  "use strict";

  const dimensions = {
    pitch: 8.4, diameter: 6.55, wire: 1.75, lead: 262, apothem: 19.67,
    heated: 600, entrance: 615, discharge: 115, total: 2000, wallTC: 0.35, bulkTC: 0.5, groove: 0.38
  };
  const { pitch, diameter, lead, apothem, groove, wallTC } = dimensions;
  const rows = [[11,12,13], [10,3,4,14], [9,2,1,5,15], [8,7,6,16], [19,18,17]];
  const pins = rows.flatMap((row,j) => row.map((id,i) => ({
    id, x:(i-(row.length-1)/2)*pitch, y:(j-2)*pitch*Math.sqrt(3)/2
  })));
  const locations = new Map(pins.map(p => [p.id,p]));
  const planes = { A:38, B:300, C:562 };

  // Fig. 16 locates the measured channels. Nominal center estimates are
  // symmetric for the interior triangles. Edge channels use the figure.
  const height = pitch * Math.sqrt(3) / 2;
  const bulk = [
    ["S2", -pitch/2, height/3],
    ["S5", pitch/2, -height/3],
    ["S22", pitch, height*2/3],
    ["S26", -pitch/2, apothem-1.46],
    ["S33", -19.85, -3.15]
  ];

  // Pin, angle clockwise from +x in the plan, adjacent subchannel.
  // The third position on pin 5 follows its published 120° spacing.
  const wall = [
    [1,150,"S2"], [1,-30,"S5"], [2,30,"S2"], [4,90,"S5"],
    [5,-150,"S5"], [5,90,"S22"], [5,-30,null], [6,-30,"S22"],
    [7,-90,"S2"], [9,-140,"S33"], [16,-150,"S22"],
    [18,135,"S26"], [19,45,"S26"]
  ];
  function inWall(pin, degrees) {
    const center = locations.get(pin);
    const radius = diameter/2 - groove + wallTC/2;
    const angle = degrees * Math.PI / 180;
    return { x:center.x + radius*Math.cos(angle), y:center.y + radius*Math.sin(angle) };
  }
  const sensors = [];
  Object.entries(planes).forEach(([plane,z],i) => {
    bulk.forEach(([channel,x,y],j) => sensors.push({
      id:1+i*5+j, type:"bulk", channel, pin:null, x,y,z, plane
    }));
    wall.forEach(([pin,angle,channel],j) => sensors.push({
      id:16+i*13+j, type:"wall", channel, pin, ...inWall(pin,angle), z, plane
    }));
  });
  for (let j=0;j<13;j++) {
    // Pin 3 has one fixed generatrix. Its angle here is schematic.
    sensors.push({ id:55+j, type:"axial", pin:3, channel:null,
      ...inWall(3,90), z:planes.A + j*lead/6, plane:["A","B","C"][j/6] || null });
  }
  sensors.sort((a,b) => a.id-b.id);
  window.FPSGeometry = { dimensions, planes, pins, rows, sensors };
})();
