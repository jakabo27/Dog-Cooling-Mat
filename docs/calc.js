// Design math for the cooling mat's TEC drive stage. Used by index.html.
(function (root) {
  "use strict";

  const LIMITS = {
    chargePumpMa: 30,   // DRV8718-Q1 VCP load limit, VM >= 9 V, tripler mode
    gateDriveMa: 62,    // DRV8718-Q1 largest IDRIVE setting (typical)
    fetMaxC: 150,
    driverMaxC: 150,
  };

  // Columns of the FET comparison: RDS(on) in mOhm and the rise/fall time assumed for each.
  const FETS = [
    { part: "CSD17570Q5B", rds: 0.92, t: 600 },
    { part: "CSD17573Q5B", rds: 1.45, t: 200 },
    { part: "CSD17576Q5B", rds: 2.9, t: 100 },
    { part: "CSD17581Q5A", rds: 4.2, t: 70 },
    { part: "CSD17577Q5A", rds: 5.8, t: 50, used: true },
    { part: "CSD17578Q5A", rds: 9.3, t: 35 },
    { part: "CSD17579Q5A", rds: 13.3, t: 23 },
  ];

  const TECS = {
    "TEC1-12705": { r: 2.5, imax: 4 },
    "TEC1-12706": { r: 2.0, imax: 4.2 },
    "TEC1-12715": { r: 0.75, imax: 7 },
  };

  const DEFAULTS = {
    vm: 12, fkhz: 100, duty: 50, tecR: 2.0, tecImax: 4.2,
    l: 10, c: 22, esr: 0,
    rds: 5.8, qg: 27, qgd: 2.8, vsd: 0.8, thetaFet: 50,
    current: 5, idrive: 62, bridges: 8, freewheel: "passive", ambient: 25,
  };

  function compute(p) {
    const f = p.fkhz * 1e3, L = p.l * 1e-6, C = p.c * 1e-6, D = p.duty / 100;
    const switching = D > 0 && D < 1;

    // Output LC filter
    const f0 = 1 / (2 * Math.PI * Math.sqrt(L * C));
    const dIL = p.vm * D * (1 - D) / (L * f);                    // A peak-to-peak
    const dV = dIL * (p.esr / 1000 + 1 / (8 * f * C));           // V peak-to-peak
    const tecRipple = dV / p.tecR;
    const n = tecRipple / p.tecImax;
    const coolingLost = 1 - 1 / (1 + n * n);
    const tecCurrent = D * p.vm / p.tecR;                        // ignores Seebeck voltage

    // Switching edges and gate drive
    const tEdge = p.qgd * 1e-9 / (p.idrive / 1000);              // s
    const switchingFets = p.bridges * (p.freewheel === "active" ? 2 : 1);
    const ivcp = switching ? p.qg * 1e-9 * f * switchingFets : 0; // A

    // FET losses (high side switches the load, low side freewheels)
    const I = p.current, R = p.rds / 1000;
    const pHigh = D * I * I * R + (switching ? p.vm * I * 2 * tEdge * f : 0);
    const pLow = p.freewheel === "active" ? (1 - D) * I * I * R : (1 - D) * I * p.vsd;

    // Gate driver, same method as the original spreadsheet
    const pDriver = 2 * p.vm * ivcp + p.vm * 0.0135 + 3.3 * 0.010;

    return {
      f0, dIL, iPeak: p.current + dIL / 2, dV, tecRipple, coolingLost, tecCurrent,
      tEdge, switchingFets, ivcp,
      pHigh, tHigh: p.ambient + pHigh * p.thetaFet,
      pLow, tLow: p.ambient + pLow * p.thetaFet,
      pDriver, tDriver: p.ambient + 25.6 * pDriver,
    };
  }

  // Worst-case FET temperature used for the comparison table (spreadsheet method).
  function sweepTemp(p, fet, fkhz) {
    const I = p.current;
    const loss = I * I * fet.rds / 1000 * 2 + p.vm * I * 2 * fet.t * 1e-9 * fkhz * 1e3;
    return p.ambient + loss * p.thetaFet;
  }

  const api = { LIMITS, FETS, TECS, DEFAULTS, compute, sweepTemp };
  if (typeof module !== "undefined") module.exports = api;
  else root.Calc = api;
})(this);
