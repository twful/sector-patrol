"""Additional regression checks: malformed sources, bytes, and shared memory."""
import unittest
from assembler import read_source
from interpreter import make_machine
from tests.helpers import source_path
from uvm.registry import isa_for, language_for
from uvm.codec import assemble, disassemble
from uvm.model import UVMError

class Validation(unittest.TestCase):
    def test_bad_operands(self):
        for task, source in [
            (1, "ldi r128, 1"),
            (1, "ldi r0, 67108864"),
            (2, '[{"op":"push","args":[256]}]'),
            (2, '[{"op":"pow","args":[0,1.5]}]'),
            (3, "ld,2048"),
        ]:
            with self.subTest(task=task, source=source):
                with self.assertRaises(UVMError):
                    language_for(task).parse(source)

    def test_corrupt_binary(self):
        for task in (1,2,3):
            isa=isa_for(task)
            program=read_source(task,source_path(task,"spec"))
            data=assemble(program,isa)
            with self.subTest(task=task):
                with self.assertRaises(UVMError):
                    disassemble(data[:-1],isa)
                with self.assertRaises(UVMError):
                    disassemble(bytes([0]),isa)
                # First instruction has padding in all three specs.
                size=program[0].spec.size
                corrupt=bytearray(data)
                corrupt[size-1] |= 0x80
                with self.assertRaises(UVMError):
                    disassemble(corrupt,isa)

    def test_unified_memory(self):
        # First st changes the next opcode at byte address 10 to zero.
        # If instructions were fetched from a different memory area this
        # corrupted opcode would not be observed.
        isa=isa_for(3)
        source="ldi,0\nst,10\nldi,42\n"
        data=assemble(language_for(3).parse(source),isa)
        machine=make_machine(3,data)
        with self.assertRaisesRegex(UVMError,"Unknown opcode 0 at 10"):
            machine.run()
        self.assertEqual(machine.memory.read(10), 0)

    def test_stack_underflow(self):
        isa=isa_for(2)
        data=assemble([isa.instruction("st",[])],isa)
        with self.assertRaisesRegex(UVMError,"Stack underflow"):
            make_machine(2,data).run()

    def test_signed_constant_roundtrip(self):
        for task, name, args in [(1,"ldi",(0,-67108864)),(3,"ldi",(-1073741824,))]:
            isa=isa_for(task)
            program=[isa.instruction(name,args)]
            data=assemble(program,isa)
            self.assertEqual(disassemble(data,isa),program)
