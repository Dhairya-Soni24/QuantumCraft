import assert from "node:assert";
import { parseAngle, formatAngle } from "./lib/angles.js";
import { parseQiskitCodeToAST } from "./lib/codeParser.js";
import { generateQiskitCode } from "./lib/codeGenerators.js";

const close = (a, b) => Math.abs(a - b) < 1e-9;

// parseAngle
assert.ok(close(parseAngle("pi/2"), Math.PI / 2));
assert.ok(close(parseAngle("np.pi/4"), Math.PI / 4));
assert.ok(close(parseAngle("-π"), -Math.PI));
assert.ok(close(parseAngle("2*pi/3"), (2 * Math.PI) / 3));
assert.strictEqual(parseAngle("0.5"), 0.5);
for (const bad of ["", "abc", "pi/0", "1/0", "--1"]) assert.strictEqual(parseAngle(bad), null, bad);

// formatAngle
assert.strictEqual(formatAngle(Math.PI / 2), "π/2");
assert.strictEqual(formatAngle((-3 * Math.PI) / 4), "-3π/4");
assert.strictEqual(formatAngle(0), "0");
assert.strictEqual(formatAngle(1.234), "1.23");

// Parser: angle expressions no longer collapse to 0, and "phase" maps to "p".
const ast = parseQiskitCodeToAST(
  "from qiskit import QuantumCircuit\nqc = QuantumCircuit(1)\nqc.rx(np.pi/2, 0)\nqc.phase(pi/4, 0)\n"
);
assert.strictEqual(ast.circuit_ast[0].gate, "rx");
assert.ok(close(ast.circuit_ast[0].params[0], Math.PI / 2));
assert.strictEqual(ast.circuit_ast[1].gate, "p");
assert.ok(close(ast.circuit_ast[1].params[0], Math.PI / 4));

// Generator: p stays a phase gate, so code -> AST -> code keeps it.
const code = generateQiskitCode(ast);
assert.ok(code.includes(`qc.p(${Math.PI / 4}, 0)`), code);
assert.strictEqual(parseQiskitCodeToAST(code).circuit_ast[1].gate, "p");

console.log("✅ angle parsing, formatting and phase-gate round trip passed");
