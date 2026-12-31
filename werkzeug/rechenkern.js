// Baut den Rechenkern des Scanners (WebAssembly mit SIMD) und gibt ihn als Base64 aus. Der Text steht in scan.js als KERN.
// NODE_PATH=<ordner mit wabt>/node_modules node werkzeug/rechenkern.js
// Er bildet für n Abdrücke zu je 96 Bytes das Skalarprodukt mit dem gesuchten Abdruck (96 Zahlen zu 16 Bit).
const D = 96;
let k = '';
for (let j = 0; j < D / 8; j++) k += `(local.set $s (i32x4.add (local.get $s) (i32x4.dot_i16x8_s (v128.load8x8_s offset=${j * 8} (local.get $v)) (v128.load offset=${j * 16} (local.get $q)))))\n`;
const wat = `(module (import "m" "m" (memory 1))
 (func (export "f") (param $v i32) (param $n i32) (param $q i32) (param $o i32) (local $s v128)
  (loop $l
   (local.set $s (v128.const i32x4 0 0 0 0))
   ${k}
   (i32.store (local.get $o) (i32.add (i32.add (i32x4.extract_lane 0 (local.get $s)) (i32x4.extract_lane 1 (local.get $s))) (i32.add (i32x4.extract_lane 2 (local.get $s)) (i32x4.extract_lane 3 (local.get $s)))))
   (local.set $v (i32.add (local.get $v) (i32.const ${D}))) (local.set $o (i32.add (local.get $o) (i32.const 4)))
   (br_if $l (local.tee $n (i32.sub (local.get $n) (i32.const 1)))))))`;
require('wabt')().then(w => { const m = w.parseWat('k.wat', wat, { simd: true }); m.validate({ simd: true }); process.stdout.write(Buffer.from(m.toBinary({}).buffer).toString('base64')); });
