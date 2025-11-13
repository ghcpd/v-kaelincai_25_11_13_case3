from PIL import Image, ImageDraw, ImageFont
import os

root = os.path.abspath(os.path.dirname(__file__))
projects = [
    ('Project_A_FlickerUI', ['t1_single_user', 't2_dual_simultaneous', 't3_rapid_cursor_motion', 't4_multi_user_load', 't5_network_jitter']),
    ('Project_B_SmoothUI', ['t1_single_user', 't2_dual_simultaneous', 't3_rapid_cursor_motion', 't4_multi_user_load', 't5_network_jitter'])
]

for pr, tests in projects:
    outdir = os.path.join(root, pr, 'screenshots')
    os.makedirs(outdir, exist_ok=True)
    for t in tests:
        img = Image.new('RGB', (900, 360), color=(250,250,250))
        d = ImageDraw.Draw(img)
        d.rectangle([20,40,200,160], outline=(35,78,200), width=4)
        d.text((30,30), f"{pr} - {t}", fill=(20,20,20))
        # Save placeholders for both pre/post pattern
        prefix = 'pre' if pr.startswith('Project_A') else 'post'
        img.save(os.path.join(outdir, f'screenshot_{prefix}_{t}_1.png'))
        img.save(os.path.join(outdir, f'screenshot_{prefix}_{t}_multi.png'))

print('Sample placeholder images generated for both projects.')
