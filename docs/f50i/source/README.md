# F50I · 設計原始檔及重建

要列印請直接開啟 [Bambu Studio 專案](../print/F50I_Orange_B201_X1C_PETG.3mf)。要改造則先複製整個資料夾，保留原件和校驗清單。以下指令在解壓後、含有 `START.html` 的目錄執行。

## 核對下載及重建單件

可用標準 Python 3.11 以上核對 ZIP 或解壓後的內容。校驗用於比對版本，沒有數位簽章。

```powershell
python -B source/verify_package.py
python -B source/verify_package.py ../F50_B201_Integrated_v01.zip
```

完整環境記錄在 [environment.json](environment.json)。本版在 64 位 Windows、Python 3.12.14 上建模。下列範例使用獨立環境，工作目錄位於交付包外。若工作目錄已經有 `F50I.step`，請指定另一個空目錄。

```powershell
python -m venv ../f50i-env
$py = "../f50i-env/Scripts/python.exe"
& $py -m pip install -r source/requirements-cad.txt
& $py -B source/rebuild.py --check --work ../f50i-check
& $py -B source/rebuild.py --work ../f50i-build
```

1. `--check` 會核對 [F50 原始 STEP](input/F50.step) 的 SHA-256、實體數與有效性，並用 [H1 密度](fields/H1/field.npz) 更新輪廓。原版應見到 1 個有效實體與 10 個鏤空。
2. 完整重建會切出端口、背部凹座、斜長槽與輪廓，建圓角，將新座與原 F50 做實體聯集，再匯出、讀回檢查。上緣曲面在 X=0 分為兩個曲面區段以改善 STEP 交換時的積分穩定性，仍然只有一個實體。
3. 取工作目錄中的 **`F50I_seam.step`** 作為最終單件 STEP，對應交付的 [F50I_Orange_B201.step](../cad/F50I_Orange_B201.step)。取 **`F50I_Orange_B201.stl`** 作為列印方向網格。`combined.*` 為裝配座標，`F50I.step` 為曲面處理前的中間檔。STEP 的輸出時間與識別碼可不同，請比對實體數、體積及表面。

## 選用試裝片

另有 [gauge.py](gauge.py) 可從完整 STEP 截出選用的相機試裝片。可在完整重建後，將環境變數 `CAM_TMP` 設為前述工作目錄的絕對路徑，再執行 `python -B source/gauge.py cut`。取 `TEST_ONLY_F50I_B201_M2p5.stl` 作為試片，勿裝到手臂。已完成的[試片專案](../optional_fit/TEST_ONLY_B201_M2p5.3mf) 可直接開啟。

## 若要重算拓樸

要從設計域重算密度可使用下列指令。

```powershell
& $py -m pip install cvxopt==1.3.3 threadpoolctl==3.8.0
& $py -B source/rebuild.py --optimize --work ../f50i-solve
```

使用具 CHOLMOD 的 CVXOPT。`--optimize` 會先以 H1 規格重算密度再重建零件，較直接重建耗時。原始試驗 [H1](fields/H1/study.json)、[H2](fields/H2/study.json)、[H3](fields/H3/study.json)、[H4](fields/H4/study.json) 分別保留場值、載荷、參數和迭代紀錄。`H1/contours.json` 另列平滑後各孔輪廓和邊距。各組的目標密度及格網不同，不能僅以歸一化柔度挑選跨組最優解。

## 座標與更改位置

| 檔案 | 功能及座標 |
|---|---|
| [base.py](base.py) | 夾爪座標 G 的 X 橫跨雙指，Y 向上，Z 朝指尖。長度單位 mm。 |
| [design.py](design.py) | 安裝中心參考點 G=(0,63,−19.30)，繞 X 轉 37°。局部 U 橫跨板寬、V 指向板頂、N 沿鏡頭朝外。列印方向為 +N。 |
| [carrier_specs.py](carrier_specs.py) | 板厚 1.5、銅柱高 9、內孔示例 28、槽軸距範圍 27.8–29.2、肋板厚度 3.56、螺絲承壓段 1.80。局部 N=0.74 為柱腳接面，PCB 中面在 10.49，鏡頭前端在 36.24。 |
| [carrier_opt.py](carrier_opt.py) · [contours.py](contours.py) | 多方向 SIMP 柔度計算、過濾、密度等值線和可列印邊距處理。 |
| [carrier.py](carrier.py) · [solid.py](solid.py) · [seam.py](seam.py) | 原 F50 單件沿 G.Z 加 0.20 mm 後與斜面聯集。單件 STEP 已扣回 0.20 mm。替換時可直接使用原件基準。 |
| [fit.py](fit.py) · [service.py](service.py) · [stack_sweep.py](stack_sweep.py) | 接口、螺絲工具、分步拆裝和舊件推入路徑。 |
| [access_probe.py](access_probe.py) · [drive82.py](drive82.py) | 手腕中立時的握柄及插拔空間，原組裝順序中的 82 mm 開口與 F60 滑入路徑。 |
| [toolpaths.py](toolpaths.py) · [borecheck.py](borecheck.py) | 從 Bambu Studio 切片路徑估計相機槽、原 J5 和 F6 通孔及螺絲頭空間。需先產生切片的逐段路徑資料。 |
| [motion.py](motion.py) · [optical_margin.py](optical_margin.py) · [routefit.py](routefit.py) | 附近運動範圍、取景與線材例子。 |
| [plate_fea.py](plate_fea.py) · [tetra.py](tetra.py) · [mechanics.py](mechanics.py) | 獨立四面體線彈性比較。詳見[驗證摘要](../verification/README.md)。 |

孔距若偏離正方形、銅柱高度或板後接頭改變，請同步更改凹座中心、柱腳和相機參考件，再重查鎖附、淨空、USB 及取景。長槽中心線沿對角線，X、Y 無法獨立調節。原始碼的開孔數、面選取及幾何檢查針對本版設定，改尺寸後可能需相應更新。不要縮放整個 F50I，原舵機與夾爪接口也會跟著變。

## 選用的完整組立及展示工具

`rebuild.py` 僅重建單件，已附使用的 F50 和密度場。其餘腳本保留本次分析、切片、示意圖及組立流程，會使用外部模型、工作檔或額外套件。完整機構使用 [SO-ARM103 原版 engineering](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/tree/cf82303b68d602a10ed0ac9bfd9c56fca89115f4/engineering)。可將 `SO103_ENG` 設為該目錄的絕對路徑，`CAM_TMP` 指向工作目錄，`CAM_OUT` 指向新的輸出資料夾，請勿指向原始檔或已簽收的列印專案。展示腳本需另有 Blender、Three.js、Node/Playwright、字型或本機 Bambu Studio。已完成的 [3D](../F50_B201_3D.html) 可直接離線開啟。

[修改與來源說明](../notices/CHANGES.md)　·　[回檔案索引](../README.md)
