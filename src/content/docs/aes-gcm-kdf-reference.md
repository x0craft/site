---
title: "Authenticated Encryption & Key Derivation Reference"
description: "Production patterns for AES-256-GCM, AES-CBC + HMAC-SHA256 fallback, HKDF domain separation, and envelope rotation in .NET and Go."
category: "Cryptography"
order: 1
pubDate: 2026-08-14
updatedDate: 2026-10-19
tags: ["cryptography", "aes-gcm", "hkdf", "dotnet", "go", "security"]
---

## Design Principles

Authenticated Encryption with Associated Data (AEAD) binds confidentiality, integrity, and context into a single primitive. Unauthenticated encryption modes (such as raw AES-CBC without a MAC) are vulnerable to padding-oracle and chosen-ciphertext attacks and must never be deployed.

1. **Prefer AES-256-GCM** when hardware AES-NI / ARMv8 Crypto extensions are available and message-per-key nonce limits are respected.
2. **Use Encrypt-then-MAC (`AES-256-CBC + HMAC-SHA256`)** only for legacy runtime interoperability, with independent keys derived from a master key via `HKDF-SHA256`.
3. **Always bind Associated Authenticated Data (AAD)** containing tenant ID, record ID, key version, and schema version to prevent ciphertext relocation across records.
4. **Never reuse a `(key, nonce)` pair** under GCM. Use a 96-bit CSPRNG nonce only with strict per-key rotation bounds, or derive a fresh per-message data encryption key (DEK) with HKDF.

> [!CAUTION]
> Reusing a 96-bit AES-GCM nonce with the same encryption key leaks the XOR of both plaintexts and enables an attacker to recover the GHASH authentication key `H`, breaking integrity for all future messages encrypted under that key.

## Wire Format Specification

Every encrypted payload uses a self-describing binary envelope:

```text
+---------+------------+-------------+---------------------+--------------------+
| Version | KeyVersion | Nonce (12B) | Ciphertext (N B)    | Auth Tag (16B)     |
| 1 byte  | 2 bytes BE | 96 bits     | Variable            | 128 bits           |
+---------+------------+-------------+---------------------+--------------------+
```

- `Version`: `0x01` for `AES-256-GCM`, `0x02` for `AES-256-CBC + HMAC-SHA256`.
- `KeyVersion`: Unsigned 16-bit big-endian integer identifying the active KEK/master secret.
- `AAD` (not stored in ciphertext, reconstructed by caller): `"{tenantId}:{entityType}:{entityId}:v{version}:kv{keyVersion}"`.

## Domain-Separated Key Derivation (HKDF)

Never use a single raw key for both encryption and MAC verification, or across distinct environments. Derive purpose-specific subkeys with explicit `info` context strings:

```go
package x0crypto

import (
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"crypto/sha256"
	"encoding/binary"
	"errors"
	"io"

	"golang.org/x/crypto/hkdf"
)

const (
	envelopeVersion byte = 0x01
	nonceSize            = 12
	tagSize              = 16
	headerSize           = 3 + nonceSize
)

// DeriveDEK derives a 256-bit data encryption key bound to a key version and purpose.
func DeriveDEK(masterKey []byte, salt []byte, purpose string) ([]byte, error) {
	if len(masterKey) < 32 {
		return nil, errors.New("master key must be at least 256 bits")
	}
	r := hkdf.New(sha256.New, masterKey, salt, []byte("x0craft:v1:"+purpose))
	dek := make([]byte, 32)
	if _, err := io.ReadFull(r, dek); err != nil {
		return nil, err
	}
	return dek, nil
}

// SealGCM encrypts plaintext with AES-256-GCM and binds aad to the authentication tag.
func SealGCM(dek []byte, keyVersion uint16, plaintext, aad []byte) ([]byte, error) {
	block, err := aes.NewCipher(dek)
	if err != nil {
		return nil, err
	}
	aead, err := cipher.NewGCM(block)
	if err != nil {
		return nil, err
	}

	nonce := make([]byte, nonceSize)
	if _, err := io.ReadFull(rand.Reader, nonce); err != nil {
		return nil, err
	}

	out := make([]byte, headerSize, headerSize+len(plaintext)+tagSize)
	out[0] = envelopeVersion
	binary.BigEndian.PutUint16(out[1:3], keyVersion)
	copy(out[3:headerSize], nonce)

	return aead.Seal(out, nonce, plaintext, aad), nil
}
```

## .NET Reference Implementation

In modern .NET (`net8.0+`), `System.Security.Cryptography.AesGcm` and `HKDF` provide zero-allocation span primitives:

```csharp
using System.Buffers.Binary;
using System.Security.Cryptography;
using System.Text;

public static class EnvelopeCrypto
{
    private const byte VersionGcm = 0x01;
    private const int NonceBytes = 12;
    private const int TagBytes = 16;

    public static byte[] DeriveSubkey(ReadOnlySpan<byte> masterKey, ReadOnlySpan<byte> salt, string purpose)
    {
        var info = Encoding.UTF8.GetBytes($"x0craft:v1:{purpose}");
        return HKDF.DeriveKey(HashAlgorithmName.SHA256, masterKey, 32, salt, info);
    }

    public static byte[] Encrypt(ReadOnlySpan<byte> dek, ushort keyVersion, ReadOnlySpan<byte> plaintext, ReadOnlySpan<byte> aad)
    {
        var result = new byte[3 + NonceBytes + plaintext.Length + TagBytes];
        result[0] = VersionGcm;
        BinaryPrimitives.WriteUInt16BigEndian(result.AsSpan(1, 2), keyVersion);

        var nonce = result.AsSpan(3, NonceBytes);
        RandomNumberGenerator.Fill(nonce);

        var ciphertext = result.AsSpan(3 + NonceBytes, plaintext.Length);
        var tag = result.AsSpan(3 + NonceBytes + plaintext.Length, TagBytes);

        using var aes = new AesGcm(dek, TagBytes);
        aes.Encrypt(nonce, plaintext, ciphertext, tag, aad);
        return result;
    }
}
```

## Key Rotation Checklist

- Increment `KeyVersion` before writing new envelopes; retain previous KEK versions in KMS/Key Vault for read-path decryption.
- Verify constant-time tag comparison on fallback HMAC paths (`CryptographicOperations.FixedTimeEquals` in .NET, `hmac.Equal` in Go).
- Enforce a maximum of $2^{32}$ random-nonce encryptions per single DEK; rotate DEKs automatically via per-batch HKDF salts.
