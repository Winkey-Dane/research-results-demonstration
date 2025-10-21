# 侧边栏布局优化说明

## 概述
本次更新将整个应用程序的布局优化为侧边栏(Sidebar)导航模式,提供更现代化和友好的用户体验。

## 主要改进

### 1. 新增侧边栏导航组件 (`widgets/sidebar.py`)
- **功能**: 提供主要功能模块的快速切换
- **特性**:
  - 固定宽度(260px)的侧边栏
  - 渐变背景设计
  - 图标 + 文字的导航按钮
  - 激活状态的视觉反馈
  - 底部用户信息和退出登录区域

#### 侧边栏导航项目
- 🏠 主页 (main)
- 🖼️ 图片处理 (image_process)
- 🤖 模型库 (model_list)
- 📊 数据集浏览 (dataset_list)
- ⚡ 模型演示 (model_demo)

### 2. 主容器布局 (`widgets/main_container.py`)
- **结构**: 水平布局,左侧侧边栏 + 右侧内容区域
- **特性**:
  - 无缝集成侧边栏和内容堆栈
  - 内容区域自适应占据剩余空间

### 3. 路由系统升级 (`core/router.py`)
- **双层堆栈结构**:
  - 外层堆栈: 登录页 ↔ 主容器
  - 内层堆栈: 各功能模块页面切换
- **智能导航**:
  - 自动管理侧边栏激活状态
  - 支持页面切换动画
  - 处理登录/登出流程

### 4. 视图页面优化
所有内容页面已优化:
- ✅ 移除重复的顶部导航栏
- ✅ 统一的页面背景渐变
- ✅ 更大的内边距和间距
- ✅ 现代化的标题样式
- ✅ 优化的卡片布局

#### 已更新的视图:
- `MainView.py` - 功能卡片式主页
- `ImageProcessView.py` - 移除顶部导航
- `ModelListView.py` - 优化布局和样式
- `DatasetListView.py` - 优化布局和样式
- `ModelDemoView.py` - 移除顶部导航

### 5. 样式系统增强 (`styles/theme.qss`)
新增样式:
- 侧边栏容器样式
- 侧边栏按钮(激活/未激活)样式
- 功能卡片样式
- 悬停效果

## 技术亮点

### 布局层次
```
QMainWindow
└── QStackedWidget (outer_stack)
    ├── LoginView (index 0)
    └── MainContainer (index 1)
        ├── Sidebar (固定宽度)
        └── QStackedWidget (content_stack)
            ├── MainView
            ├── ImageProcessView
            ├── ModelListView
            ├── DatasetListView
            ├── ModelDemoView
            └── ...
```

### 信号流
```
用户操作 → Sidebar.navigate 信号
         ↓
    Router.handle_navigate()
         ↓
    更新侧边栏状态 + 切换内容页面
```

## 使用方法

### 启动应用
```bash
python main.py
```

### 导航流程
1. 登录后自动进入主页,显示侧边栏
2. 点击侧边栏按钮切换功能模块
3. 侧边栏始终可见,提供持久导航
4. 点击"退出登录"返回登录页

### 编程方式导航
```python
from core.signal_bus import SignalBus

# 导航到指定页面
SignalBus().navigate.emit('model_list')
```

## 设计原则

1. **一致性**: 所有功能模块共享相同的侧边栏导航
2. **可用性**: 减少点击次数,快速访问各功能
3. **视觉层次**: 清晰的视觉分隔和状态反馈
4. **响应式**: 内容区域自适应窗口大小

## 未来扩展

### 添加新的导航项
在 `widgets/sidebar.py` 的 `create_navigation_section()` 方法中添加:

```python
{
    "name": "新功能",
    "route": "new_feature",
    "icon": "path/to/icon.png"
}
```

### 注册新页面
在 `core/router.py` 的 `__init__()` 方法中添加:

```python
from views.NewFeatureView import NewFeatureView
self.register('new_feature', NewFeatureView(self))
```

## 兼容性
- PyQt6
- Python 3.8+
- 支持 Windows, macOS, Linux

## 性能
- 延迟加载: 所有视图在启动时创建,无运行时延迟
- 流畅动画: 使用 slide_switch 实现页面切换动画
- 轻量级: 侧边栏组件占用资源少

