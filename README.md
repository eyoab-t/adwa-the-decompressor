# The Decompressor

**Category:** pwn · **Difficulty:** Insane · **Port:** 8098

Nightfall Hosting's CDN cache-warm decompressor (`nightfall_lz`, v0.9.2) was
pushed to production without a fuzzing pass. A single hardened
`static-pie` binary remains exposed over TCP; each connection gets a fresh
process.

## Service

```text
host: <challenge-host>
port: 8098
binary: bin-sdk/lz-hard
```

Wire format (stdin, byte stream):

```text
0x01 <len_hi> <len_lo> <literal bytes...>   emit literal bytes
0x00                                        end of stream
```

`len` is a 16-bit big-endian length.

## Local run

```sh
docker compose up -d
# or run the binary directly:
./bin-sdk/lz-hard
```

The local compose flag is a test value, not the event flag. The Adwa platform
injects the real per-player flag at runtime.

## Flag

The dynamic platform flag is printed by the service when the challenge is
solved. Submit the printed flag.

```text
AdwaCTF{the_decompressor_<16-hex-hmac>}
```
