# -*- coding: utf-8 -*-
"""把生成的明文页面加密成 index.html（AES-256-GCM + PBKDF2，密码来自环境变量 PAGE_PASS）"""
import base64, os, sys
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes

SRC = '港彩澳彩预测.html'
DST = 'index.html'
TPL = 'lock_tpl.html'
ITER = 100000


def main():
    pw = os.environ.get('PAGE_PASS', '').strip()
    if not pw:
        print('缺少 PAGE_PASS 环境变量，跳过加密（会生成明文）')
        return 2
    html = open(SRC, 'rb').read()
    salt = get_random_bytes(16)
    iv = get_random_bytes(12)
    key = PBKDF2(pw, salt, dkLen=32, count=ITER, hmac_hash_module=SHA256)
    c = AES.new(key, AES.MODE_GCM, nonce=iv)
    ct, tag = c.encrypt_and_digest(html)
    blob = base64.b64encode(salt + iv + ct + tag).decode()
    tpl = open(TPL, encoding='utf-8').read()
    out = tpl.replace('__B64__', blob)
    open(DST, 'w', encoding='utf-8').write(out)
    print('加密完成：明文 %d 字节 → index.html %d 字节' % (len(html), len(out)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
