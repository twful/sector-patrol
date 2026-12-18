#include "native.h"
#include <math.h>
#include <string.h>

/* xorshift32 requires a nonzero state. */
static uint32_t state = UINT32_C(2463534242);

void rnd_seed(uint32_t seed)
{
    state = seed ? seed : UINT32_C(2463534242);
}

uint32_t rnd(void)
{
    uint32_t x = state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    state = x;
    return x;
}

double sum(const double *values, size_t count)
{
    double total = 0.0;
    for (size_t i = 0; i < count; ++i) {
        total += values[i];
    }
    return total;
}

/* Classic fast inverse square root: IEEE-754 binary32 and one
   Newton-Raphson step. memcpy avoids strict-aliasing violations. */
float rsqrt(float x)
{
    uint32_t bits;
    float y;
    if (x == 0.0f) return INFINITY;
    if (x < 0.0f || isnan(x)) return NAN;
    if (isinf(x)) return 0.0f;
    if (x < 0x1p-126f) {
        /* Normalize subnormal inputs before applying the approximation. */
        return 4096.0f * rsqrt(x * 0x1p24f);
    }
    memcpy(&bits, &x, sizeof bits);
    bits = UINT32_C(0x5f3759df) - (bits >> 1);
    memcpy(&y, &bits, sizeof y);
    y *= 1.5f - (0.5f * x * y) * y;
    return y;
}

int smooth(const double *values, double *out, size_t count, double alpha)
{
    if (!isfinite(alpha) || alpha < 0.0 || alpha > 1.0) return 1;
    if (count == 0) return 0;
    if (!values || !out) return 1;
    out[0] = values[0];
    for (size_t i = 1; i < count; ++i) {
        out[i] = alpha * values[i] + (1.0 - alpha) * out[i - 1];
    }
    return 0;
}
