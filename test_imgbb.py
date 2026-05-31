import requests, base64

key = '4926d1f11c87db62e477e3c2b75c4b6e'
# minimal 1x1 pixel PNG
img_b64 = base64.b64encode(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\x0bIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82').decode()

r = requests.post('https://api.imgbb.com/1/upload', data={'key': key, 'image': img_b64}, timeout=15)
print(f'Status: {r.status_code}')
print(r.text[:500])
