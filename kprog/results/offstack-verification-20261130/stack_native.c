/* A bounded, dynamic stack byte catches simulator frames above 512 bytes.
 * Both client ABI fixtures provide a readable first context word. */
int trusted_entry(void *context)
{
    volatile unsigned char bytes[1024];
    unsigned index = *(volatile unsigned *)context & 1023U;
    bytes[index] = 2;
    return bytes[index];
}
