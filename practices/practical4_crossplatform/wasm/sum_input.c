extern int prompt(void);
extern void alert(int value);

void sum_input(void) {
    int sum = 0;
    int x = prompt();
    while (x != 0) {
        sum = sum + x;
        x = prompt();
    }
    alert(sum);
}
