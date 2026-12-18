#ifndef NATIVE_H
#define NATIVE_H
#include <stddef.h>
#include <stdint.h>
#if defined(_WIN32) && defined(NATIVE_BUILD)
# define NATIVE_API __declspec(dllexport)
#elif defined(_WIN32) && defined(NATIVE_IMPORT)
# define NATIVE_API __declspec(dllimport)
#else
# define NATIVE_API
#endif
NATIVE_API void rnd_seed(uint32_t seed);
NATIVE_API uint32_t rnd(void);
NATIVE_API double sum(const double *values, size_t count);
NATIVE_API float rsqrt(float x);
NATIVE_API int smooth(const double *values, double *out, size_t count, double alpha);
#endif
