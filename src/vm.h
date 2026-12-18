#ifndef SECTOR_VM_H
#define SECTOR_VM_H
/* C core exports only plain signed 32-bit integers; no host dependencies. */
int vm_reset(void);
int vm_load_byte(int index, int value);
int vm_set_length(int size);
int vm_read(int index);
int vm_write(int index, int value);
int vm_run(int input);
#endif
