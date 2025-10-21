# 应用程序架构说明

## 整体架构

### 应用层次结构

```
┌─────────────────────────────────────────────────────────┐
│                    QMainWindow                          │
│  (main_window - 应用程序主窗口)                          │
└─────────────────────────────────────────────────────────┘
                          │
                          ├── centralWidget: QStackedWidget (outer_stack)
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 │
 ┌─────────────┐   ┌──────────────┐        │
 │ LoginView   │   │MainContainer │        │
 │ (index 0)   │   │  (index 1)   │        │
 └─────────────┘   └──────────────┘        │
                          │                 │
                          │                 │
            ┌─────────────┴─────────────┐   │
            │                           │   │
            ▼                           ▼   │
     ┌──────────┐            ┌──────────────────┐
     │ Sidebar  │            │  content_stack   │
     │(260px 固定)│           │  (QStackedWidget)│
     │          │            │                  │
     │ • 主页   │            │ • MainView       │
     │ • 图片处理│            │ • ImageProcess   │
     │ • 模型库  │            │ • ModelList      │
     │ • 数据集  │            │ • DatasetList    │
     │ • 模型演示│            │ • ModelDemo      │
     │          │            │ • ...            │
     │ [退出]   │            │                  │
     └──────────┘            └──────────────────┘
```

## 核心组件

### 1. Router (路由管理器)
**文件**: `core/router.py`

**职责**:
- 管理页面注册和切换
- 处理导航信号
- 维护双层堆栈结构
- 管理登录状态

**关键方法**:
```python
- register(name, widget)      # 注册页面
- handle_navigate(name)        # 处理导航请求
```

### 2. Sidebar (侧边栏)
**文件**: `widgets/sidebar.py`

**职责**:
- 显示导航菜单
- 管理按钮状态
- 发送导航信号
- 显示用户信息

**组件**:
- SidebarButton: 导航按钮
- Logo区域
- 导航菜单区域
- 底部用户区域

### 3. MainContainer (主容器)
**文件**: `widgets/main_container.py`

**职责**:
- 整合侧边栏和内容区域
- 管理水平布局
- 提供访问接口

### 4. SignalBus (信号总线)
**文件**: `core/signal_bus.py`

**职责**:
- 全局事件通信
- 解耦组件依赖

**信号**:
```python
navigate = pyqtSignal(str)  # 导航信号
```

## 数据流

### 导航流程

```
用户点击侧边栏按钮
    │
    ▼
SidebarButton.clicked
    │
    ▼
Sidebar.on_button_clicked(route)
    │
    ├─ Sidebar.set_active_page(route)  # 更新UI
    │
    ▼
Sidebar.navigate.emit(route)
    │
    ▼
Router.handle_navigate(route)
    │
    ├─ 特殊处理登录页
    │
    ├─ 更新侧边栏状态
    │     └─ Sidebar.set_active_page(route)
    │
    └─ 切换内容页面
          └─ slide_switch(content_stack, index)
```

### 登录流程

```
用户在 LoginView 输入凭据
    │
    ▼
点击登录按钮
    │
    ▼
SignalBus().navigate.emit('main')
    │
    ▼
Router.handle_navigate('main')
    │
    ├─ is_logged_in = False → True
    │
    ├─ outer_stack 切换到 index 1 (MainContainer)
    │
    └─ 显示主页内容
```

### 退出流程

```
用户点击侧边栏退出按钮
    │
    ▼
Sidebar.navigate.emit('login')
    │
    ▼
Router.handle_navigate('login')
    │
    ├─ is_logged_in = True → False
    │
    └─ outer_stack 切换到 index 0 (LoginView)
```

## 视图系统

### 页面注册表
```python
pages = {
    'main': MainView,
    'image_process': ImageProcessView,
    'model_list': ModelListView,
    'dataset_list': DatasetListView,
    'model_demo': ModelDemoView,
    'dataset_gallery:SAR': DatasetGalleryView(SAR),
    'dataset_gallery:Visible': DatasetGalleryView(Visible),
}
```

### 视图生命周期
1. **创建**: Router初始化时创建所有视图实例
2. **注册**: 添加到content_stack
3. **激活**: 通过导航切换显示
4. **销毁**: 应用退出时自动销毁

## 样式系统

### 样式文件
**文件**: `styles/theme.qss`

**层次**:
```
全局样式 (QWidget)
    │
    ├─ 侧边栏样式
    │   ├─ Sidebar容器
    │   └─ SidebarButton (激活/未激活)
    │
    ├─ 功能卡片样式
    │   └─ FeatureCard
    │
    ├─ 按钮样式
    │   ├─ primary-btn
    │   ├─ secondary-btn
    │   └─ flat-btn
    │
    └─ 页面容器样式
        ├─ page-main
        ├─ page-login
        └─ ...
```

## 扩展指南

### 添加新页面

#### 1. 创建视图文件
```python
# views/NewFeatureView.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel

class NewFeatureView(QWidget):
    def __init__(self, router):
        super().__init__()
        self.router = router
        self.init_ui()
    
    def init_ui(self):
        self.setObjectName("page-new-feature")
        # ... 页面布局
```

#### 2. 在Router中注册
```python
# core/router.py
from views.NewFeatureView import NewFeatureView

# 在 __init__ 中添加
self.register('new_feature', NewFeatureView(self))
```

#### 3. 在Sidebar中添加导航
```python
# widgets/sidebar.py
# 在 navigation_items 列表中添加
{
    "name": "新功能",
    "route": "new_feature",
    "icon": "path/to/icon.png"
}
```

#### 4. (可选) 添加样式
```css
/* styles/theme.qss */
QWidget#page-new-feature {
    background: #ffffff;
}
```

### 添加新的信号

#### 1. 在SignalBus中定义
```python
# core/signal_bus.py
class SignalBus(QObject):
    navigate = pyqtSignal(str)
    new_signal = pyqtSignal(str, int)  # 新信号
```

#### 2. 发送信号
```python
SignalBus().new_signal.emit("data", 123)
```

#### 3. 连接信号
```python
SignalBus().new_signal.connect(self.handler_function)
```

## 性能优化

### 当前实现
- **预加载**: 所有视图在启动时创建
- **优点**: 页面切换无延迟
- **缺点**: 启动时间略长,内存占用略高

### 优化方案 (未来)
可以实现延迟加载:
```python
def lazy_load_page(self, name):
    if name not in self.pages:
        # 动态创建视图
        view = self.create_view(name)
        self.register(name, view)
    return self.pages[name]
```

## 依赖关系

```
main.py
  └─ core/app.py
      ├─ core/router.py
      │   ├─ widgets/main_container.py
      │   │   └─ widgets/sidebar.py
      │   │
      │   ├─ views/LoginView.py
      │   ├─ views/MainView.py
      │   ├─ views/ImageProcessView.py
      │   ├─ views/ModelListView.py
      │   ├─ views/DatasetListView.py
      │   ├─ views/ModelDemoView.py
      │   └─ views/DatasetGalleryView.py
      │
      └─ core/signal_bus.py

widgets/custom_widgets.py (共享组件)
  ├─ ImageButton
  ├─ ModelSelector
  ├─ PictureFrameWidget
  └─ ...

styles/theme.qss (全局样式)
```

## 最佳实践

1. **组件通信**: 优先使用SignalBus,避免直接引用
2. **样式管理**: 使用QSS而非内联样式
3. **命名规范**: 
   - 路由名称: 小写+下划线 (snake_case)
   - 组件名称: 大驼峰 (PascalCase)
   - 方法名称: 小写+下划线 (snake_case)
4. **模块化**: 每个视图独立文件,职责单一
5. **可维护性**: 添加必要的文档注释

## 调试技巧

### 查看当前页面
```python
print(f"当前页面: {self.router.content_stack.currentWidget()}")
```

### 查看路由表
```python
print(f"已注册页面: {list(self.router.pages.keys())}")
```

### 监听导航事件
```python
def debug_navigate(name):
    print(f"[DEBUG] 导航到: {name}")

SignalBus().navigate.connect(debug_navigate)
```

