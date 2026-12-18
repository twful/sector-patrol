"""Unit, integration and state-transition model tests for the C implementation."""
import ctypes
import os
from pathlib import Path
import subprocess
import unittest
from tools.assemble import assemble
from tests.model import Model, STATE_ADDRESSES, sequences

ROOT=Path(__file__).resolve().parents[1]
LIB=Path(os.environ.get("GAME_LIB",ROOT/"build"/("game.dll" if os.name=="nt" else "libgame.so"))).resolve()
NATIVE=Path(os.environ.get("GAME_EXE",ROOT/"build"/("sector_patrol.exe" if os.name=="nt" else "sector_patrol"))).resolve()

class AssemblerTests(unittest.TestCase):
    def test_signed_little_endian_and_labels(self):
        self.assertEqual(assemble("push -2\nstore 1\nstart:\nload 1\njz start\nhalt\n"),
                         bytes.fromhex("01 fe ff ff 03 01 00 00 02 01 00 00 0d 08 00 00 00 00 00 00"))
    def test_invalid_source(self):
        for text in ["jmp missing","load 128","push 1000001","jmp 1","x:\nx:\nhalt",
                     "halt 1","nope",""]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError): assemble(text)

class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vm=ctypes.CDLL(str(LIB))
    def initialise(self,source):
        code=assemble(source)
        self.vm.vm_reset()
        for i,b in enumerate(code): self.assertEqual(self.vm.vm_load_byte(i,b),0)
        self.assertEqual(self.vm.vm_set_length(len(code)),0)
    def test_vm_arithmetic_indirect_and_condition(self):
        self.initialise("push 9\npush 5\nsub\npush 3\nadd\nstore 20\npush 21\nload 20\nstorex\npush 21\nloadx\npush 7\neq\njz fail\npush 30\npush 6\npush 3\nand\nstorex\nhalt\nfail:\npush -1\nstore 30\nhalt")
        self.assertEqual(self.vm.vm_run(0),0)
        self.assertEqual(self.vm.vm_read(20),7)
        self.assertEqual(self.vm.vm_read(21),7)
        self.assertEqual(self.vm.vm_read(30),2)
    def test_vm_bounds_and_fuel(self):
        for src,want in [("add\nhalt",-2),("push -1\nloadx\nstore 1\nhalt",-3),
                         ("start:\njmp start",-4),("push 1000000\npush 1\nadd\nstore 1\nhalt",-3),
                         ("halt",-0)]:
            with self.subTest(src=src):
                self.initialise(src)
                self.assertEqual(self.vm.vm_run(0),want)
        self.assertEqual(self.vm.vm_load_byte(8192,0),-3)
        self.assertEqual(self.vm.vm_load_byte(0,256),-3)
        self.assertEqual(self.vm.vm_write(128,0),-3)
        self.assertEqual(self.vm.vm_set_length(3),-5)
        self.initialise("halt")
        self.assertEqual(self.vm.vm_run(16),-3)
        self.vm.vm_load_byte(0,255)
        self.assertEqual(self.vm.vm_run(0),-1)
    def test_stack_overflow(self):
        self.initialise("push 0\n"*65+"halt\n")
        self.assertEqual(self.vm.vm_run(0),-2)

class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vm=ctypes.CDLL(str(LIB))
    def state(self):
        return [self.vm.vm_read(i) for i in STATE_ADDRESSES]
    def test_model_sequences(self):
        for label,actions in sequences():
            with self.subTest(sequence=label):
                self.assertEqual(self.vm.game_start(),0)
                model=Model()
                self.assertEqual(self.state(),model.state())
                for tick,action in enumerate(actions):
                    model.step(action)
                    self.assertEqual(self.vm.game_step(action),0)
                    self.assertEqual(self.state(),model.state(),f"{label} tick={tick}")
                    self.assertEqual(self.vm.vm_read(5)+10*self.vm.vm_read(7),60)
                    self.assertTrue(0<=self.vm.vm_read(2)<=31)
    def test_win_and_loss(self):
        self.assertEqual(self.vm.game_start(),0)
        for _ in range(230): self.assertEqual(self.vm.game_step(0),0)
        self.assertEqual(self.vm.vm_read(1),3)
        self.assertEqual(self.vm.game_step(8),0)
        model=Model()
        for _ in range(220):
            if model.phase!=1:break
            key=model.bot();model.step(key)
            self.assertEqual(self.vm.game_step(key),0)
        self.assertEqual(self.vm.vm_read(1),2)
        self.assertEqual(self.vm.vm_read(5),60)
        self.assertEqual(self.vm.vm_read(7),0)
    def test_native_cli(self):
        keys="a"*20+"d"*5+"f"+"."*7
        model=Model()
        for k in keys: model.step({"a":1,"d":2,"f":4}.get(k,0))
        got=subprocess.check_output([str(NATIVE),"--script",keys],text=True).strip()
        self.assertEqual(got,f"phase={model.phase} score={model.score} player={model.player} remaining={model.remaining}")

if __name__=="__main__":
    unittest.main()
