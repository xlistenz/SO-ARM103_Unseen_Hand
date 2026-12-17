# UH02 的運動模型

這兩份 URDF 用來對照設計軸位、檢視 3D 姿態和計算夾爪開口。請將文件與 `meshes/` 放在同一目錄。這個資料夾內的 OBJ 已換算成公尺，僅供顯示。要列印時請用 [Bambu Studio 專案](../../05_bambu/)，檢查實體零件時可用 [組裝 STEP](../)。

- [UH02_Leader.urdf](UH02_Leader.urdf) 包含主動臂、握把與扳機。第六個關節 `gripper` 表示扳機角度。
- [UH02_Follower.urdf](UH02_Follower.urdf) 包含從動臂、平行滑指、雙光軸與兩顆軸承。第六個關節 `gripper` 是齒輪相對於 40 mm 開口的轉角。左右滑指各有一個 `mimic` 直線關節。
- [L_map.json](L_map.json) 和 [F_map.json](F_map.json) 對照分件、顯示網格及連桿座標。矩陣平移欄以 mm 記錄，URDF 內用 m 與 rad。[verification.json](verification.json) 記錄另一套讀取器逐幀比對的差異。

## 座標和換算

每一臂的 `table_origin` 位於 J1 軸線與桌面的交點。+X 朝前，+Z 朝上。兩臂放在同一場景時，依手冊的桌面配置把主動臂平移到從動臂的 +Y 方向 0.500 m。兩份檔案使用相同關節名稱，請分開載入或使用不同命名空間。

前五軸依序為 `shoulder_pan`、`shoulder_lift`、`elbow_flex`、`wrist_flex`、`wrist_roll`。轉角依當地 +Z 右手定則。從臂的 `tool_frame` 為夾爪座標 G，`tcp` 是指尖中央，`finger_r` 與 `finger_l` 原點相距即為開口。正的 `gripper` 轉角代表張開。以 18 齒、節距 2.512 mm 計算，輸入角度 θ 使用 rad。

```text
r = 18 × 2.512 / (2π) = 7.19635 mm
開口 w = 40 + 2 r θ       mm
從臂 θ = (w − 40) / (2 r)  rad
兩側行程各為 r θ，方向相反。
```

若讀取器忽略 mimic，請對兩個滑動關節各給同一個數值 `(w − 40) / 2000` m。正負方向已由兩側關節的軸向決定。預留的 `camera_optical_reference` 為假想鏡心，+Z 沿視軸，`camera_cable_exit` 為預留出口。它們均取自 [相機空間假設](../../02_mechanism/camera_space.json)，不表示有裝相機。

## 離線讀取範例

在本資料夾，以 Python 3.12 和 [選用套件](../../src/requirements-urdf.txt) 讀取。只執行正向運動學。

```python
import math
import numpy as np
from yourdfpy import URDF

m = URDF.load("UH02_Follower.urdf", load_meshes=True)
radius = 18 * 2.512 / (2 * math.pi)
width = 62.0
m.update_cfg({"gripper": (width - 40) / (2 * radius)})
a = m.get_transform("finger_l")[:3, 3]
b = m.get_transform("finger_r")[:3, 3]
print(round(1000 * np.linalg.norm(a - b), 3))  # 62.0
```

## 讀回結果

[獨立讀取檢查](verification.json) 用 yourdfpy 0.0.60 重播 10 條 100 Hz 路徑，共 31,690 對主從姿勢。從臂兩指尖中點和匯出軌跡的最大差為 0.0000064 mm。連續更新時，場景圖曾略過 8 次小於 0.00001 mm 的微小位移，兩指間距差最大 0.0000091 mm。強制重算後差值低於 0.000000001 mm。這些數字只檢查單位、符號和幾何座標轉換，無法代表實物精度。

## 適用界線

這裡只含剛體顯示和相對運動。角度上下界沿用數位檢查範圍，沒有保證任意組合都安全。模型省略軟線、桌夾、接觸、慣量、摩擦和控制器。effort 與 velocity 的 0 是停用占位值。不可直接用於硬體控制、速度設定、接觸判斷或動力學試驗。請在 [互動檢視器](../../UnseenHand.html) 看含活動線路的路徑，依 [試裝表](../../Fit_Check.html) 做實機主從校正。上游模型與改造授權見 [NOTICE](../../NOTICE.md)。
