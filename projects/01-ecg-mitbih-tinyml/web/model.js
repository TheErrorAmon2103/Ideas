// TinyECGNet forward pass with int8 weights, a line-for-line port of results/tinyml/ecg_model.c.
function makeModel(W) {
  const deq = (layer) => {
    const per = layer.w.length / layer.s.length;
    return { w: Float32Array.from(layer.w, (q, i) => q * layer.s[Math.floor(i / per)]), b: layer.b, shape: layer.shape };
  };
  const L = { c1: deq(W.c1), c2: deq(W.c2), c3: deq(W.c3), f1: deq(W.f1), f2: deq(W.f2) };

  function conv(inp, cin, len, P) {
    const [cout, , k] = P.shape, pad = k >> 1, out = new Float32Array(cout * len);
    for (let o = 0; o < cout; o++)
      for (let t = 0; t < len; t++) {
        let acc = P.b[o];
        for (let c = 0; c < cin; c++)
          for (let j = 0; j < k; j++) {
            const ti = t + j - pad;
            if (ti >= 0 && ti < len) acc += inp[c * len + ti] * P.w[(o * cin + c) * k + j];
          }
        out[o * len + t] = acc > 0 ? acc : 0;
      }
    return out;
  }
  function pool(inp, ch, len) {
    const h = len >> 1, out = new Float32Array(ch * h);
    for (let c = 0; c < ch; c++) for (let t = 0; t < h; t++) out[c * h + t] = Math.max(inp[c * len + 2 * t], inp[c * len + 2 * t + 1]);
    return out;
  }
  function dense(inp, P, relu) {
    const [nout, nin] = P.shape, out = new Float32Array(nout);
    for (let o = 0; o < nout; o++) {
      let acc = P.b[o];
      for (let i = 0; i < nin; i++) acc += inp[i] * P.w[o * nin + i];
      out[o] = relu && acc < 0 ? 0 : acc;
    }
    return out;
  }
  // beat, template: arrays of 83 z-scored samples; rr: 5 rhythm ratios. Returns logits.
  return function classify(beat, template, rr) {
    const n = beat.length, x = new Float32Array(2 * n);
    for (let t = 0; t < n; t++) { x[t] = beat[t]; x[n + t] = beat[t] - template[t]; }
    let a = pool(conv(x, 2, n, L.c1), 8, n);
    const n2 = n >> 1; a = pool(conv(a, 8, n2, L.c2), 16, n2);
    const n3 = n2 >> 1; a = conv(a, 16, n3, L.c3);
    const h = new Float32Array(16 + rr.length);
    for (let c = 0; c < 16; c++) { let m = 0; for (let t = 0; t < n3; t++) m += a[c * n3 + t]; h[c] = m / n3; }
    for (let i = 0; i < rr.length; i++) h[16 + i] = (rr[i] - W.rr_mean[i]) / W.rr_std[i];
    return Array.from(dense(dense(h, L.f1, true), L.f2, false));
  };
}
if (typeof module !== "undefined") module.exports = { makeModel };
