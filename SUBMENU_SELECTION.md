# 子菜单选中功能说明

## 新增功能

### 1. 子菜单项可选中
子菜单项现在支持选中状态，点击后会高亮显示。

### 2. 父子联动高亮
当子菜单项被选中时：
- ✅ **子菜单项** 显示黄色高亮 (#f7e479)
- ✅ **父菜单项** 同时显示黄色高亮
- ✅ 自动展开父菜单（如果处于折叠状态）

### 3. 无背景色
选中状态下：
- ✅ **透明背景** - 不显示灰色背景
- ✅ **纯文字高亮** - 只有文字变为黄色
- ✅ **悬停状态** - 选中时悬停也保持透明背景

### 4. 发光滑块跟随
- ✅ 点击子菜单项时，发光滑块会精确移动到该子菜单项位置
- ✅ 点击父菜单项时，滑块移动到父菜单项位置
- ✅ 平滑的动画过渡效果

## 实现细节

### SubMenuItem 类升级
```python
class SubMenuItem(QPushButton):
    """子菜单项 - 支持选中状态"""
    
    def set_active(self, active):
        """设置激活状态"""
        self.is_active = active
        self.setChecked(active)
        self.update_style()
    
    def update_style(self):
        """更新样式 - 支持激活状态"""
        if self.is_active:
            # 激活状态：黄色高亮，无背景
            background-color: transparent
            color: #f7e479
        else:
            # 未激活状态：灰色
            color: #9ca3af
```

### 父子关系映射
```python
# 存储结构
self.parent_menu_map = {
    'child_route': {
        'route': 'parent_route',
        'name': 'parent_name'
    }
}

# 使用示例
parent_info = self.parent_menu_map.get(route)
parent_route = parent_info['route']
parent_name = parent_info['name']
```

### 选中逻辑
```python
def set_active_page(self, route):
    # 1. 检查是否是子菜单项
    is_submenu = route in self.submenu_buttons
    
    # 2. 获取父菜单信息
    parent_info = self.parent_menu_map.get(route)
    
    # 3. 高亮父菜单和子菜单
    for page_route, button in self.menu_buttons.items():
        should_active = (page_route == route) or (page_route == parent_route)
        button.set_active(should_active)
    
    # 4. 高亮选中的子菜单项
    for sub_route, sub_button in self.submenu_buttons.items():
        sub_button.set_active(sub_route == route)
    
    # 5. 自动展开父菜单
    if is_submenu and parent_name:
        self.submenu_containers[parent_name].show()
    
    # 6. 移动滑块
    if is_submenu:
        self.move_glider_to_submenu_button(route)
    else:
        self.move_glider_to_button(route)
```

## 样式定义

### CSS主题文件 (theme.qss)
```css
/* 子菜单项 - 未激活 */
SubMenuItem {
  background-color: transparent;
  color: #9ca3af;
}

/* 子菜单项 - 激活状态（黄色高亮，无背景）*/
SubMenuItem:checked {
  background-color: transparent;
  color: #f7e479;
}

SubMenuItem:checked:hover {
  background-color: transparent;
}

/* 详细菜单按钮 - 激活状态（黄色高亮，无背景）*/
DetailMenuButton:checked {
  background-color: transparent;
  color: #f7e479;
}

DetailMenuButton:checked:hover {
  background-color: transparent;
}
```

## 使用示例

### 菜单配置
```python
{
    "name": "图片处理",
    "route": "image_process",
    "children": [
        {"name": "Lorem ipsum", "route": "image_process"},
        {"name": "Dolor sit amet", "route": "image_process_2"},
        {"name": "Consectetur adipiscing", "route": "image_process_3"}
    ]
}
```

### 行为演示
1. 点击 "图片处理" → 父菜单高亮，展开子菜单
2. 点击 "Lorem ipsum" → 父菜单和子菜单都高亮，滑块移动到子菜单项
3. 点击其他主菜单 → 清除所有高亮状态

## 技术特点

### ✅ 优点
- 清晰的视觉反馈
- 无背景色干扰
- 父子关系一目了然
- 发光滑块精准跟随
- 自动展开/折叠逻辑

### 🎯 关键点
1. 使用字典存储父子映射，支持快速查找
2. 透明背景确保黑色主题统一
3. 黄色高亮与发光滑块颜色一致
4. 自动展开确保用户体验流畅

## 数据结构

```python
# 主菜单按钮
self.menu_buttons = {
    'route1': DetailMenuButton,
    'route2': DetailMenuButton,
}

# 子菜单按钮
self.submenu_buttons = {
    'child_route1': SubMenuItem,
    'child_route2': SubMenuItem,
}

# 父子映射
self.parent_menu_map = {
    'child_route1': {'route': 'route1', 'name': 'Parent Name'},
    'child_route2': {'route': 'route1', 'name': 'Parent Name'},
}

# 子菜单容器
self.submenu_containers = {
    'Parent Name': QWidget,
}
```

## 文件修改清单
1. `widgets/sidebar.py`
   - SubMenuItem类：添加激活状态支持
   - DetailSidebar类：添加父子映射和联动逻辑
   - 添加move_glider_to_submenu_button方法

2. `styles/theme.qss`
   - 添加SubMenuItem:checked样式
   - 修改DetailMenuButton:checked样式（移除灰色背景）




