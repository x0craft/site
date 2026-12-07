---
title: "Applied Cryptography in Production: AES-GCM, CBC+HMAC Fallbacks, and HKDF"
description: "Practical engineering patterns for building misuse-resistant symmetric encryption envelopes in .NET and Go without falling into nonce-reuse or padding-oracle traps."
pubDate: 2026-10-29
updatedDate: 2026-11-04
heroImage: "/assets/heroes/crypto-vault.svg"
HeroCaption: "Envelope encryption pipeline: Master KEK -> HKDF-SHA256 domain separation -> AES-256-GCM with bound AAD."
tags: ["cryptography", "aes-gcm", "hkdf", "dotnet", "golang", "security"]
category: "Cryptography"
featured: true
referencedDocs: ["aes-gcm-kdf-reference"]
referencedStatuses: ["q4p8n1z"]
---

Most production cryptography bugs aren't caused by broken ciphers. AES-256 is fine. SHA-256 is fine. Failures happen in the **glue code**: unauthenticated CBC mode exposed to a padding oracle, static IVs hardcoded in config, reused GCM nonces, or master keys shared across unrelated environments.

When designing data-at-rest and envelope encryption libraries across .NET and Go services, the goal isn't cleverness; it is **making misuse structurally difficult**.

## Why Raw AES-CBC Is Never Enough

If an application encrypts payloads with AES-CBC and fails to verify an authentication tag *before* decrypting, an attacker who can flip bits in the ciphertext and observe whether decryption throws a padding exception can recover plaintext byte by byte.

### Authenticated Encryption (AEAD) First

Modern platforms should standardize on **AES-256-GCM** (or ChaCha20-Poly1305 where hardware AES acceleration is absent). AEAD primitives produce both ciphertext and an authentication tag in one pass, and allow binding **Associated Authenticated Data (AAD)** (metadata that is integrity-checked without being encrypted).

```text
AAD = "{tenant_id}:{entity_type}:{record_id}:v1:kv{key_version}"
```

Binding tenant and record identifiers into AAD eliminates **ciphertext transplantation**: an attacker with database write access cannot copy an encrypted blob from Tenant A's row into Tenant B's row and trick the service into decrypting it.

## Avoiding the AES-GCM Nonce Reuse Catastrophe

> [!CAUTION]
> AES-GCM is brutally unforgiving of `(key, nonce)` reuse. Even a single collision reveals the XOR of the two plaintexts and leaks information sufficient to forge future authentication tags under the same key.

### Strategy A: 96-bit CSPRNG Nonces with Strict Volume Caps

With a 96-bit random nonce, the birthday bound reaches a $2^{-32}$ collision probability around $2^{32}$ (~4.29 billion) messages under a single key. Enforce hard rotation policies well below that ceiling (for instance, rotating at $2^{24}$ messages or every 30 days).

### Strategy B: Per-Envelope HKDF Subkeys

For high-throughput pipelines where counting messages across distributed stateless workers is impractical, generate a 128-bit or 256-bit random **per-message salt** and derive a fresh 256-bit Data Encryption Key (DEK) using `HKDF-SHA256`:

```go
func EncryptEnvelope(masterKey []byte, keyVer uint16, plaintext, aad []byte) ([]byte, error) {
	salt := make([]byte, 16)
	if _, err := io.ReadFull(rand.Reader, salt); err != nil {
		return nil, err
	}

	// Derive a single-use DEK bound to version and purpose
	r := hkdf.New(sha256.New, masterKey, salt, []byte("x0craft:envelope:gcm:v1"))
	dek := make([]byte, 32)
	if _, err := io.ReadFull(r, dek); err != nil {
		return nil, err
	}

	// Zero DEK after sealing
	defer func() {
		for i := range dek {
			dek[i] = 0
		}
	}()

	block, err := aes.NewCipher(dek)
	if err != nil {
		return nil, err
	}
	aead, err := cipher.NewGCM(block)
	if err != nil {
		return nil, err
	}

	nonce := make([]byte, aead.NonceSize())
	if _, err := io.ReadFull(rand.Reader, nonce); err != nil {
		return nil, err
	}

	// Prefix envelope with version + keyVer + salt + nonce
	out := make([]byte, 3+len(salt)+len(nonce), 3+len(salt)+len(nonce)+len(plaintext)+aead.Overhead())
	out[0] = 0x01
	binary.BigEndian.PutUint16(out[1:3], keyVer)
	copy(out[3:], salt)
	copy(out[3+len(salt):], nonce)

	return aead.Seal(out, nonce, plaintext, aad), nil
}
```

With a fresh salt per envelope, the effective nonce+salt space expands far beyond birthday collision risk while keeping every operation stateless.

> [!TIP]
> Always zero ephemeral DEK byte slices (`for i := range dek { dek[i] = 0 }` or `CryptographicOperations.ZeroMemory` in .NET) immediately after sealing or opening the payload.

## Handling Legacy Runtimes with AES-CBC + HMAC-SHA256

Occasionally, legacy .NET Framework or external partner integrations lack native AEAD support. When falling back to `AES-256-CBC`, follow **Encrypt-then-MAC** strictly:

1. Derive **two independent 256-bit keys** via HKDF with distinct info strings (`"enc-key"` and `"mac-key"`). Never pass the same key to AES and HMAC.
2. Compute `HMAC-SHA256` over `version || keyVersion || iv || ciphertext || aad`.
3. Verify the HMAC using **constant-time comparison** (`CryptographicOperations.FixedTimeEquals` in .NET, `hmac.Equal` in Go) *before* invoking the AES decryptor.

## Cross-Language Verification Tests

Whenever .NET and Go services exchange encrypted envelopes, maintain a shared suite of **known-answer test (KAT) vectors** in version control. Every build should verify that Go can decrypt .NET ciphertexts, .NET can decrypt Go ciphertexts, and tampering with any single byte of AAD, version header, ciphertext, or tag fails cleanly.
