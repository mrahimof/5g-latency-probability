// SIMULATED data only. Single-server FIFO queue (M/M/1 when burst = 1).
// Packets arrive in groups of `burst`; groups arrive as a Poisson process of
// rate lambda/burst, so the average packet rate is lambda either way.
// Service times are exponential with rate mu. Latency = queue wait + service.
// Usage: queue_sim mu load burst packets warmup seed threshold_ms
// Prints: n  sum_latency_seconds  violations
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>

static uint64_t s[4];
static uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t next(void) {  // xoshiro256**
  uint64_t r = rotl(s[1] * 5, 7) * 9, t = s[1] << 17;
  s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3]; s[2] ^= t; s[3] = rotl(s[3], 45);
  return r;
}
static double unif(void) { return ((next() >> 11) + 0.5) * (1.0 / 9007199254740992.0); }
static double expo(double rate) { return -log(unif()) / rate; }

int main(int argc, char **argv) {
  if (argc != 8) { fprintf(stderr, "bad args\n"); return 1; }
  double mu = atof(argv[1]), load = atof(argv[2]);
  int burst = atoi(argv[3]); long packets = atol(argv[4]), warmup = atol(argv[5]);
  uint64_t seed = strtoull(argv[6], 0, 10); double thr = atof(argv[7]) / 1000.0;
  uint64_t z = seed;  // splitmix64 seeding
  for (int i = 0; i < 4; i++) { z += 0x9E3779B97F4A7C15ULL; uint64_t x = z;
    x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL; x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL; s[i] = x ^ (x >> 31); }
  double lambda = load * mu, arrival = 0, departure = 0, sum = 0;
  long viol = 0, n = 0; int group = 0;
  for (long i = 0; i < warmup + packets; i++) {
    if (group == 0) arrival += expo(lambda / burst);
    group = (group + 1) % burst;
    departure = (arrival > departure ? arrival : departure) + expo(mu);
    if (i >= warmup) { double d = departure - arrival; sum += d; n++; if (d > thr) viol++; }
  }
  printf("%ld %.12f %ld\n", n, sum, viol);
  return 0;
}
