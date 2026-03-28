from PIL import Image, ImageDraw

# 创建一个200x200的圆形默认头像
size = 200
img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# 绘制圆形背景（使用渐变色效果）
for i in range(size):
    for j in range(size):
        # 计算到中心的距离
        dx = i - size // 2
        dy = j - size // 2
        distance = (dx ** 2 + dy ** 2) ** 0.5
        if distance <= size // 2:
            # 创建渐变色效果
            ratio = distance / (size // 2)
            r = int(100 + ratio * 50)
            g = int(150 + ratio * 30)
            b = int(200 + ratio * 20)
            img.putpixel((i, j), (r, g, b, 255))

# 绘制用户图标（简化的人形）
# 头部
center_x, center_y = size // 2, size // 2
head_radius = 35
head_y = center_y - 25
draw.ellipse([center_x - head_radius, head_y - head_radius, 
              center_x + head_radius, head_y + head_radius], 
             fill=(255, 255, 255, 230))

# 身体
body_top = head_y + head_radius + 5
body_bottom = size - 30
body_width = 50
draw.ellipse([center_x - body_width, body_top, 
              center_x + body_width, body_bottom], 
             fill=(255, 255, 255, 230))

# 保存
img.save('d:\\font_end\\Whole\\static\\images\\default-avatar.png')
print("Default avatar created successfully!")
