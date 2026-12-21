const code = linkCode.replace(/-/g, '').toUpperCase();

const key = hkdf(
    sha256,
    hexToBytes(vault_seed),
    utf8ToBytes('wasla::vault::v3::dz|' + code),
    utf8ToBytes('wasla-local-message-key'),
    32
);
