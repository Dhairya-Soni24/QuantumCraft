"""Built-in curriculum: the single source for seed_all_tables.py and the
offline fallback in routers/courses_router.py.

The "c-NNN" / "l-NNN" ids are used only offline. The seed script drops them
and lets Postgres assign UUIDs, mapping lessons to courses by course id.
"""

STARTER_COURSES = [{'id': 'c-001',
  'title': 'Introduction to Quantum Computing',
  'description': 'Learn the fundamentals of qubits, superposition, entanglement, and simple '
                 'quantum algorithms.',
  'difficulty': 'beginner'},
 {'id': 'c-002',
  'title': 'Quantum Algorithms & Oracles',
  'description': 'Explore quantum speedups through phase kickback, oracle querying, Grover search, '
                 'and the Quantum Fourier Transform.',
  'difficulty': 'intermediate'},
 {'id': 'c-003',
  'title': 'Quantum Protocols & Error Correction',
  'description': 'Master quantum teleportation, superdense coding, and multi-qubit error '
                 'correction codes against decoherence.',
  'difficulty': 'advanced'}]

STARTER_LESSONS = [{'id': 'l-001',
  'course_id': 'c-001',
  'title': 'Qubit Basics and Dirac Notation',
  'content': 'A qubit (quantum bit) is the fundamental unit of quantum information. Unlike a '
             'classical bit which is strictly 0 or 1, a qubit exists as a linear combination of '
             'both states in Dirac bra-ket notation:\n'
             '\n'
             '$$|\\psi\\rangle = \\alpha|0\\rangle + \\beta|1\\rangle$$\n'
             '\n'
             'where $\\alpha$ and $\\beta$ are complex probability amplitudes satisfying the '
             'normalization condition:\n'
             '\n'
             '$$|\\alpha|^2 + |\\beta|^2 = 1$$\n'
             '\n'
             'When measured in the computational basis, the state collapses to $|0\\rangle$ with '
             'probability $|\\alpha|^2$ and to $|1\\rangle$ with probability $|\\beta|^2$.',
  'position': 1},
 {'id': 'l-002',
  'course_id': 'c-001',
  'title': 'Superposition and the Hadamard Gate',
  'content': 'Superposition is the ability of a quantum system to exist simultaneously across '
             'multiple basis states. The Hadamard gate (H) is the primary tool for creating equal '
             'superposition. When applied to the ground state $|0\\rangle$, it produces:\n'
             '\n'
             '$$H|0\\rangle = |+\\rangle = \\frac{|0\\rangle + |1\\rangle}{\\sqrt{2}}$$\n'
             '\n'
             'Similarly, when applied to $|1\\rangle$, it produces:\n'
             '\n'
             '$$H|1\\rangle = |-\\rangle = \\frac{|0\\rangle - |1\\rangle}{\\sqrt{2}}$$\n'
             '\n'
             'Measuring state $|+\\rangle$ yields a 50% chance of observing 0 and a 50% chance of '
             'observing 1.',
  'position': 2},
 {'id': 'l-003',
  'course_id': 'c-001',
  'title': 'Entanglement and Bell States',
  'content': 'Quantum Entanglement is a correlation between qubits such that the quantum state of '
             'each particle cannot be described independently of the state of the others.\n'
             '\n'
             'The canonical way to generate an entangled Bell State is by placing Qubit 0 into '
             'superposition with a Hadamard gate, then using a Controlled-NOT (CNOT) gate with '
             'Qubit 0 as control and Qubit 1 as target:\n'
             '\n'
             '$$|\\Phi^+\\rangle = \\frac{|00\\rangle + |11\\rangle}{\\sqrt{2}}$$\n'
             '\n'
             'Measuring Qubit 0 immediately determines the state of Qubit 1, even if they are '
             'physically separated across light-years.',
  'position': 3},
 {'id': 'l-004',
  'course_id': 'c-001',
  'title': 'Pauli and Phase Rotation Gates',
  'content': 'Quantum computation utilizes single-qubit rotation gates to navigate around the 3D '
             'Bloch Sphere:\n'
             '\n'
             '1. **Pauli-X:** Bit-flip gate ($X|0\\rangle = |1\\rangle$, $X|1\\rangle = '
             '|0\\rangle$).\n'
             '2. **Pauli-Y:** Bit and phase flip ($Y|0\\rangle = i|1\\rangle$, $Y|1\\rangle = '
             '-i|0\\rangle$).\n'
             '3. **Pauli-Z:** Phase-flip gate ($Z|0\\rangle = |0\\rangle$, $Z|1\\rangle = '
             '-|1\\rangle$).\n'
             '4. **S Gate & T Gate:** $\\pi/2$ and $\\pi/4$ phase rotations around the Z-axis.\n'
             '5. **Parameterized Rotations ($R_x, R_y, R_z$):** Arbitrary angle $\\theta$ '
             'rotations.',
  'position': 4},
 {'id': 'l-005',
  'course_id': 'c-002',
  'title': 'Phase Kickback and Quantum Parallelism',
  'content': 'Phase Kickback occurs when a quantum gate applied to a target qubit modifies the '
             'relative phase of the control qubit.\n'
             '\n'
             'When an eigenvalue equation $U|y\\rangle = e^{i\\theta}|y\\rangle$ holds on the '
             'target register, a controlled-$U$ gate transforms:\n'
             '\n'
             '$$|x\\rangle|y\\rangle \\longrightarrow e^{i x \\theta}|x\\rangle|y\\rangle$$\n'
             '\n'
             'This phenomenon is the fundamental mathematical mechanism behind the Deutsch-Jozsa '
             'algorithm, Grover search, and Quantum Phase Estimation.',
  'position': 1},
 {'id': 'l-006',
  'course_id': 'c-002',
  'title': 'The Deutsch-Jozsa Algorithm',
  'content': 'The Deutsch-Jozsa algorithm determines whether a black-box boolean function $f(x)$ '
             'is **Constant** (returns all 0s or all 1s) or **Balanced** (returns 0 for half of '
             'inputs and 1 for the other half).\n'
             '\n'
             '* **Classical Complexity:** Requires up to $2^{n-1} + 1$ queries in the worst case.\n'
             '* **Quantum Complexity:** Solves the problem in **exactly 1 query**!\n'
             '\n'
             'By preparing inputs in equal superposition and using Phase Kickback, constructive '
             'interference causes constant functions to measure strictly to $|00\\dots0\\rangle$, '
             'while balanced functions always measure to a non-zero state.',
  'position': 2},
 {'id': 'l-007',
  'course_id': 'c-002',
  'title': "Grover's Search Algorithm",
  'content': "Grover's Algorithm searches an unsorted database of $N = 2^n$ elements in "
             '$\\mathcal{O}(\\sqrt{N})$ time, providing a quadratic speedup over classical '
             '$\\mathcal{O}(N)$ search.\n'
             '\n'
             'It operates in two repeating iterative steps:\n'
             '1. **The Oracle ($U_\\omega$):** Flips the phase of the target marked state '
             '$|w\\rangle \\to -|w\\rangle$.\n'
             '2. **The Diffuser ($U_s$):** Inverts all amplitudes around their mean value '
             '($2|s\\rangle\\langle s| - I$).\n'
             '\n'
             'Each Grover iteration increases the probability amplitude of the target state until '
             'measurement reveals the solution with near 100% certainty.',
  'position': 3},
 {'id': 'l-008',
  'course_id': 'c-002',
  'title': 'Quantum Fourier Transform (QFT)',
  'content': 'The Quantum Fourier Transform (QFT) is the quantum analogue of the Discrete Fourier '
             'Transform (DFT). It transforms a quantum state from the computational basis into the '
             'frequency/phase basis:\n'
             '\n'
             '$$\\text{QFT}|j\\rangle = \\frac{1}{\\sqrt{N}}\\sum_{k=0}^{N-1} e^{2\\pi i j k / '
             'N}|k\\rangle$$\n'
             '\n'
             'QFT runs in $\\mathcal{O}(n^2)$ gate operations, exponentially faster than classical '
             'Fast Fourier Transform (FFT) which takes $\\mathcal{O}(n 2^n)$. It is the '
             "mathematical cornerstone of Shor's algorithm for factoring primes.",
  'position': 4},
 {'id': 'l-009',
  'course_id': 'c-003',
  'title': 'Quantum Teleportation Protocol',
  'content': 'Due to the No-Cloning Theorem, an arbitrary quantum state cannot be copied. However, '
             'Quantum Teleportation allows transmission of an unknown qubit $|\\psi\\rangle$ to a '
             'remote receiver using:\n'
             '1. One shared entangled Bell state ($|\\Phi^+\\rangle$).\n'
             '2. Two classical bits sent over standard communication channels.\n'
             '\n'
             'The sender performs a Bell-basis measurement on the source qubit and their half of '
             'the Bell pair, then transmits the 2-bit result to the receiver, who applies '
             'single-qubit corrective gates ($X^m Z^n$) to reconstruct $|\\psi\\rangle$ perfectly.',
  'position': 1},
 {'id': 'l-010',
  'course_id': 'c-003',
  'title': 'Superdense Coding',
  'content': 'Superdense Coding is the dual of quantum teleportation: it enables a sender to '
             'transmit **two classical bits** of information by physically sending only **one '
             'quantum qubit**.\n'
             '\n'
             'The protocol requires pre-sharing an entangled Bell pair between Alice and Bob. '
             'Alice applies one of four local Pauli operations ($I, X, Z, XZ$) to her qubit '
             'depending on her 2-bit message, and sends her qubit to Bob. Bob then measures both '
             'qubits in the Bell basis to decode the full 2 bits.',
  'position': 2},
 {'id': 'l-011',
  'course_id': 'c-003',
  'title': '3-Qubit Quantum Bit-Flip Error Correction',
  'content': 'Environmental noise causes quantum states to decohere. The 3-Qubit Bit-Flip code '
             'protects 1 logical qubit against unwanted Pauli-X noise by encoding it redundantly '
             'across 3 physical qubits:\n'
             '\n'
             '$$|0_L\\rangle = |000\\rangle, \\quad |1_L\\rangle = |111\\rangle$$\n'
             '\n'
             'Syndrome measurement uses ancillary qubits to detect whether a bit flip occurred on '
             'qubit 0, 1, or 2 without measuring or destroying the superposition state '
             '$|\\psi_L\\rangle = \\alpha|000\\rangle + \\beta|111\\rangle$.',
  'position': 3}]
