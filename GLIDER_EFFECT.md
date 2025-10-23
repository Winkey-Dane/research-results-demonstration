# 发光滑动指示器效果 (Glider Effect)

## 概述
已成功实现类似CSS radio-container的发光滑动指示器效果，完全按照提供的CSS代码进行了PyQt6适配。

## 主要特性

### 1. 三层发光效果
```
第一层：垂直渐变线 (1px宽)
  - 顶部透明 → 中间黄色 (#f7e479) → 底部透明
  
第二层：模糊发光效果 (模拟CSS filter: blur(10px))
  - 8层叠加渐变，模拟模糊
  - 高度占按钮的60%，垂直居中
  - 宽度约30px
  
第三层：横向渐变区域 (150px宽)
  - 从黄色半透明 (#f7e4791c) 渐变到完全透明
  - 向右延伸形成光晕效果
```

### 2. 平滑动画
- **动画时长**: 500ms
- **缓动曲线**: OutBack（弹性效果）
- **对应CSS**: `cubic-bezier(0.37, 1.95, 0.66, 0.56)`

### 3. 颜色主题
- **主色**: `#f7e479` (黄色) - 激活状态和发光效果
- **半透明**: `#f7e4791c` (28 alpha) - 光晕渐变
- **灰色**: `#9ca3af` - 未激活状态
- **浅灰**: `#d4d4d4` - 悬停状态

### 4. 双侧边栏实现

#### IconNavBar (左侧图标栏)
- 宽度: 64px
- 发光滑块宽度: 200px（向右延伸）
- 自动跟随选中的图标按钮

#### DetailSidebar (右侧详细菜单)
- 宽度: 320px（可折叠到64px）
- 发光滑块宽度: 300px（向右延伸）
- 自动跟随选中的菜单项
- 折叠时滑块自动隐藏

## 技术实现

### GliderWidget 类
```python
class GliderWidget(QWidget):
    """发光滑动指示器组件 - 完全按照CSS实现"""
    
    主要方法：
    - paintEvent(): 自定义绘制三层发光效果
    - 使用QPainter绘制渐变和多层半透明矩形
```

### 关键代码
```python
# 垂直渐变线
line_gradient = QLinearGradient(0, 0, 0, height)
line_gradient.setColorAt(0, QColor(0, 0, 0, 0))
line_gradient.setColorAt(0.5, self.main_color)
line_gradient.setColorAt(1, QColor(0, 0, 0, 0))

# 模拟blur效果 - 多层叠加
for i in range(8):
    opacity = 0.15 - (i * 0.015)
    blur_width = 3 + i * 3
    painter.setOpacity(opacity)
    painter.drawRect(1, glow_y, blur_width, glow_height)

# 横向渐变
right_gradient = QLinearGradient(1, 0, 150, 0)
right_gradient.setColorAt(0, self.main_color_opacity)
right_gradient.setColorAt(1, QColor(0, 0, 0, 0))
```

### 动画实现
```python
self.glider_animation = QPropertyAnimation(self.glider, b"pos")
self.glider_animation.setDuration(500)  # 500ms
self.glider_animation.setEasingCurve(QEasingCurve.Type.OutBack)  # 弹性效果
```

## 效果对比

### CSS 原版
```css
.glider {
  background: linear-gradient(0deg, transparent 0%, #f7e479 50%, transparent 100%);
  transition: transform 0.5s cubic-bezier(0.37, 1.95, 0.66, 0.56);
}
.glider::before {
  filter: blur(10px);
  background: #f7e479;
}
.glider::after {
  background: linear-gradient(90deg, #f7e4791c 0%, transparent 100%);
}
```

### PyQt6 实现
✅ 三层效果完全复现
✅ 动画曲线相似（OutBack vs cubic-bezier）
✅ 颜色精确匹配
✅ 自动定位和跟随

## 使用示例

```python
# 滑块会自动跟随按钮
self.icon_nav.set_active_section("home")  # 滑块移动到home按钮
self.icon_nav.set_active_section("models")  # 平滑动画移动到models按钮
```

## 文件清单
- `widgets/sidebar.py` - 主要实现文件
  - GliderWidget: 发光滑块组件
  - IconNavBar: 带滑块的图标导航栏
  - DetailSidebar: 带滑块的详细菜单
  - VerticalGradientLine: 垂直装饰线
  
- `styles/theme.qss` - 样式主题
  - 所有按钮的颜色已统一为黄色主题

## 注意事项
1. 滑块使用绝对定位，始终在最上层（raise_()）
2. 窗口大小改变时会自动重新定位
3. 折叠状态下滑块会自动隐藏
4. 首次显示时有100ms延迟以确保布局完成




