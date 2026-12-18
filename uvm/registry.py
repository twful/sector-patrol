"""Select the instruction-set architecture by task number."""
import importlib

def language_for(task):
    return importlib.import_module(f"task{task}.language")

def isa_for(task):
    return getattr(language_for(task), f"ISA{task}")
