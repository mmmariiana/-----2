import hashlib
import json
import sys
from pathlib import Path


def sha256_hex(data: str, nonce: int) -> str:
    text = data + str(nonce)
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def required_hex_zeros(starting_zeros_bits: int) -> int:
    if starting_zeros_bits % 4 != 0:
        raise ValueError('У цій простій версії starting_zeros_bits має ділитися на 4, наприклад 16, 20, 24.')
    return starting_zeros_bits // 4


def create_block(data: str, starting_zeros_bits: int, output_file: str = 'block.json'):
    zeros = required_hex_zeros(starting_zeros_bits)
    prefix = '0' * zeros

    nonce = 0
    while True:
        block_hash = sha256_hex(data, nonce)
        if block_hash.startswith(prefix):
            block = {
                'hash': block_hash,
                'data': data,
                'pow_nonce': nonce,
                'starting_zeros_bits': starting_zeros_bits
            }
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(block, f, indent=4, ensure_ascii=False)

            print('Block created successfully!')
            print('Data:', data)
            print('StartingZeros bits:', starting_zeros_bits)
            print('PoW nonce:', nonce)
            print('Block hash:', block_hash)
            print('Saved to:', output_file)
            return block
        nonce += 1


def verify_block(path_to_file: str):
    with open(path_to_file, 'r', encoding='utf-8') as f:
        block = json.load(f)

    data = block['data']
    nonce = block['pow_nonce']
    saved_hash = block['hash']
    starting_zeros_bits = block['starting_zeros_bits']

    zeros = required_hex_zeros(starting_zeros_bits)
    prefix = '0' * zeros

    calculated_hash = sha256_hex(data, nonce)

    hash_is_correct = calculated_hash == saved_hash
    zeros_are_correct = calculated_hash.startswith(prefix)

    print('Verification result:')
    print('Data:', data)
    print('PoW nonce:', nonce)
    print('Saved hash:     ', saved_hash)
    print('Calculated hash:', calculated_hash)
    print('Hash is correct:', hash_is_correct)
    print('Required zeros:', prefix)
    print('Zeros are correct:', zeros_are_correct)

    if hash_is_correct and zeros_are_correct:
        print('BLOCK IS VALID')
        return True
    else:
        print('BLOCK IS INVALID')
        return False


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage:')
        print('  python sha256_pow.py create "Your text data" 16 block.json')
        print('  python sha256_pow.py verify block.json')
        sys.exit(1)

    command = sys.argv[1]

    if command == 'create':
        data = sys.argv[2] if len(sys.argv) > 2 else 'Hello blockchain'
        starting_zeros_bits = int(sys.argv[3]) if len(sys.argv) > 3 else 16
        output_file = sys.argv[4] if len(sys.argv) > 4 else 'block.json'
        create_block(data, starting_zeros_bits, output_file)

    elif command == 'verify':
        path_to_file = sys.argv[2] if len(sys.argv) > 2 else 'block.json'
        verify_block(path_to_file)

    else:
        print('Unknown command. Use create or verify.')
