# UH02H 的造型原始檔、重建與驗證

本說明以 Windows、PowerShell、Python 3.12.14 x64 和 Bambu Studio 02.08.02.61 為基準。所有路徑從解壓後的 v02 開始。只要開啟成品時，直接使用 [START.html](../START.html)、手冊及 3MF 即可。下列工具處理檔案與模擬，不連接實機。

## 1　先驗證收到的版本

這一步只用 Python 標準函式庫。請保留完整目錄，不加 `-O`。若另有原始 17 份本機參考檔，可選用 `--originals` 指向兩個舊臂目錄的共同父目錄。

```powershell
py -3.12 src/verify.py
py -3.12 src/verify.py --zip ../../UnseenHand_UH02H_J_Full.zip
```

驗證涵蓋上游來源、硬體及螺絲、CAD、SIMP、載重、運動模型、3MF 內的網格與製程、官方切片回讀結果、頁面與所有 SHA-256。ZIP 選項另做壓縮檔內部 CRC 與逐檔雜湊比對。若壓縮檔不在上一層，可直接填絕對路徑。此處不會再次啟動切片器。

### 1.1　選用的 Bambu Studio 重切

[reslice_full.py](reslice_full.py) 逐案複製一份原始 3MF 到外部空目錄。僅呼叫本機 Bambu Studio 切片並匯出暫存檔。它會從每盤輸出標頭回讀機型、PETG、溫度等設定，核對 Z 高度序列與 3MF 的物件數、檔案雜湊、每盤內容及估重。整盤換層包含支撐和不同層高，可能比單件層數多。既有的 [重切比對](../05_bambu/reslice_check.json) 使用 02.08.02.61。其他版本會因 CLI 行為、路徑和表頭格式差異產生不同結果。

```powershell
$scratch = Join-Path $env:LOCALAPPDATA ('UH02H 重切 ' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
py -3.12 src/reslice_full.py $scratch --bambu 'C:\Program Files\Bambu Studio\bambu-studio.exe'
```

腳本不連接印表機。重切快取僅供分析，不能當成校正完成的列印工作。回讀時若使用 `--recheck`，會讀取該目錄內的既有結果，請勿指定其他版本的暫存。

## 2　重建到新的空目錄

執行前讓 OneDrive 的檔案完整下載到本機。開發環境建議放在同步目錄以外。以下路徑可自行選擇。安裝相依套件時需要網路，完整來源已在交付目錄內。若已配置 Python，可直接使用其執行檔。

```powershell
$envRoot = Join-Path $env:LOCALAPPDATA 'UH02H-dev'
py -3.12 -m venv "$envRoot/venv"
$py = Join-Path $envRoot 'venv/Scripts/python.exe'
& $py -m pip install -r src/requirements.txt
$env:PYTHONIOENCODING = 'utf-8'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '4'
$env:BAMBU_CLI = 'C:\Program Files\Bambu Studio\bambu-studio.exe'
$run = Join-Path $envRoot ('build-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
& $py src/reproduce.py $run --bambu $env:BAMBU_CLI
& $py src/compare_builds.py $run
```

[reproduce.py](reproduce.py) 將來源、上游實體、16 個三維拓樸密度快照和 30 份線路插值資料複製到新目錄。重建主從臂、夾爪、硬體、試片、暫用工具、試重塊及公差替代件。呼叫 Bambu Studio 另存專案，再用同一份已存檔案重開、重切所有盤。之後輸出 STEP、STL、走線模型與逐層檢查。可只到 `--through model` 產生 CAD 暫存與主檔輸入，或用 `--through main` 完成主專案切片。預設 `all` 會處理六份專案，包含 24 件較淺卡扣 J 版。

- 執行紀錄在新目錄的 `cache/reproduction.json`。每步輸出在 `cache/步驟名.log`。確實發生失敗時，修正該副本後以 `--resume-at 步驟名` 對同一個目錄續跑。請勿把空白目錄規則套用到續跑，亦不要混入不同設計版本。
- 機構重建使用當前版本已選的拓樸與線路。此命令不會重算全部探索、物理試驗、網頁和出版品。完整重建測試見 [production_rebuild.json](../04_cad/production_rebuild.json)。[compare_builds.py](compare_builds.py) 從交付根目錄執行，報告預設寫到新目錄的 cache。
- 比對內容包括 143 個物件的盤位、組件及列印變換、各檔 583 個專案設定、逐件覆寫、重量和時間。OCCT 可產生不同三角化，Bambu Studio 也可能有細微的路徑與時間差。對不同網格會在兩側取全部頂點、邊中點和面重心查到對方最近三角面的距離。此數據不是連續表面的嚴格誤差上界。
- 預設已產生全部可列印網格與主臂、從臂的正式 STEP。若需要產生額外的公差版本 STEP 並核對全部 143 件，在新目錄執行下面的補充檢查。此步不重切 3MF。

```powershell
$env:UH_TEMP = Join-Path $run 'cache'
Push-Location -LiteralPath $run
try {
  & $py src/packed_parts.py --make
} finally {
  Pop-Location
}
```

## 3　設計變數與單位

主檔與組裝件的版號為 UH02H，程式的版本根目錄仍為 v02。主專案以 [edition.py](edition.py) 的 PRIMARY 為準。沿用的工具、試重塊、試驗治具與公差分盤以 v02 結尾。不要從其他資料夾補進早期組裝件或短蓋。組裝圖、夾爪等檔案的對照關係可見 [STATUS](../STATUS.md)。

- [frames.py](frames.py) 保存軸位。內部平移 mm、顯示角 deg，CAD 使用欄向量與 4 × 4 變換。G 為夾爪原點。臺面原點位於 J1 下方，+X 向前、+Z 向上。URDF 對外使用 m、rad。
- [rig.py](rig.py)、[servo.py](servo.py)、[installation.py](installation.py)、[fixings.py](fixings.py) 生成結構、盤件、控制板、五金及逐孔表。[packet.py](packet.py) 依關節節點存放碰撞及列印網格。[deliver.py](deliver.py) 輸出製造件和可讀回的裝配 STEP。
- [gripper.py](gripper.py) 掌握法蘭座、墊片、齒輪、光軸孔、單側入槽與裝配相位。[variants.py](variants.py) 對應公差換件，[coupons.py](coupons.py) 管理 Q 系列試片。[jig.py](jig.py) 管理 T74、T82、T20、T40，[blocks.py](blocks.py) 管理 B1、B2，[proof_fixture.py](proof_fixture.py) 管理 T90–92 及 S90。所有試件和工具都從成品用量扣除。
- [harness.py](harness.py)、[channel.py](channel.py)、[loftwire.py](loftwire.py) 定義線路、固定卡蓋及等長轉彎。輸入的 BUS 軟線按兩端出線口量，不含插頭。變更槽位、線長、出口或關節範圍時須重算路徑庫，不能沿用舊的 NPZ。
- [grove.py](grove.py) 處理空間分枝和曲面，[sapwood.py](sapwood.py) 依優化場調節長臂，[finish.py](finish.py) 包含最終選型和重建順序。四支長臂是 F20 CX、L20 C5、F30 CK、L30 CY。扳機、握把和右指在 [leaf.py](leaf.py)，左指用相同實體繞夾爪 Z 軸轉 180° 配對。這些零件的造型和可製造性另行檢查。
- [soft_lids.py](soft_lids.py) 生成 24 件較淺卡扣，對應 [獨立 J 版專案](../05_bambu/lids/)。[snap_all.py](snap_all.py) 以每片的列印法向為基準轉換材料軸，重算兩種扣量。以 `snap_all.py 0.44` 或 `snap_all.py 0.44 --light` 分別取得 H、J。請先完成兩套蓋片、幾何和列印法向的建立。
- [build.py](build.py) 管理物件盤位與方向，[studio.py](studio.py) 管理全域及逐件參數，[extrusion.py](extrusion.py) 解析切片的分件擠出線，[inspect_studio.py](inspect_studio.py) 比對回讀設定與兩種變換，[islands.py](islands.py) 查逐層連接。切片路徑只留在獨立暫存。發布的 3MF 不含可執行 G-code。

## 4　重算拓樸並檢查敏感度

以下從未修改的交付版根目錄執行，輸出到獨立目錄。兩臂的上臂與前臂各解 A、B、C、D 四案。每案從均勻設計變數起步，採用五個載荷情境。命令會對已在暫存中達到停止條件的項目直接做比對，中斷後須在相同版本下續做。輸入、歷程、節點密度和設計變數分開檢查。時間欄不要求相同。

```powershell
& $py src/repeat_volume.py "$envRoot/volume-recheck"
```

實際結果見 [repeatability.json](../03_analysis/volume/repeatability.json)。另以中央差分核對敏感度。修改設計域、載荷或約束前先複製一份研究版，在副本中可用 `volume_opt.py F:upper:C:245` 只算一個域。[volume_opt.py](volume_opt.py) 保存有限元素、濾波、投影、更新與停止條件。[volume_report.py](volume_report.py) 和 [vol_check.py](vol_check.py) 另作檢查。三維密度場用來引導名義截面、分枝和材料配置。重建後有平順化、留實區、扣槽及列印修正，請以交付的 STEP、試片與最終分析判斷成品。較早的平面研究程式僅供比較。

## 5　分析工作順序

以下是開發階段索引。部分腳本讀取前一階段的原始路徑、網格、位移場或攝影機角度，這些大型暫存不在交付包裡。請先保留原版，使用含原始 02、03、04 資料夾的研究副本，將 UH_TEMP 指向獨立的完整重建 cache。不要對發行版直接執行會覆寫輸出的開發工具。

| 階段 | 腳本與輸出 |
|---|---|
| 連桿方案 | `volume_opt.py`、`sapwood.py`、`grove.py`、`finish.py` 與 `04_cad/link_rebuild.json`。A、B 代表件造型及 v01 對照在 `04_cad/comparison`。此處 A、B 為外觀候選代碼，與密度場代碼分開。 |
| 質量與靜力 | `ledger.py` 由正式切片重建質量和慣性。比較各版看 `03_analysis/comparison`。轉矩通常用 N·m，局部彎矩與夾爪部分用 N·mm。 |
| 結構 | `stress.py` 和 `response.py` 處理四面體元素、方向性材料及載荷響應。`elastic_stability.py` 檢查線性穩定性。`03_analysis/motion_stress` 另查路徑中的應力。材料係數為情境假設。 |
| 夾爪 | `drive.py gear`、`drive.py jaw final_studio`、`contact.py` 處理齒輪、滑座、物件接觸及摩擦。`sharing.py 0.34 0.27 +0.27` 解單側接觸。正號是張開，三份 CSV 各 5,373 筆。`proof_check.py` 驗證斷電試件的獨立 STEP、裝入方向、假想夾具、空程、止擋和重力矩。 |
| 線路與裝配 | `flex_clear.py`、`refit_bus.py`、`refit_audit.py`、`plugcheck.py`、`access.py`、`service.py` 與 `tool_sweep.py`。請一併閱讀 `02_mechanism` 內更新後的活動彎及端蓋進退紀錄。`coverview.py`、`pose_cover.py`、`angular.py` 依序準備遮蔽對照和 840 個投影組。 |
| 工作區 | `reach.py all`、`trial.py`、`supply.py`、`cycle.py 25` 產生基準結果。試重塊使用 `block_test.py moves report`。平桌變化用 `lowdesk.py moves`、`lowdesk.py moves dense`、`lowdesk.py report`、`lowdesk.py errors`。最後由 `reweigh.py` 製作實重換算資料。 |
| 離線圖與記錄 | `browserpack.py`、`analysispack.py`、`workshop.py`、`start.py` 依序處理 3D、分析、驗收與選盤頁面。前兩者需要視圖或分析場暫存。後兩者可用既有分析與 CAD 圖重建。變更試片代碼時也需同步檢查匯入對照。 |

### 5.1　替換柱的接觸比較

在研究副本中，先完成 `sharing.py 0.34 0.27 +0.27` 或沿用對應版本的三組標準輸出。[alt_sharing.py](alt_sharing.py) 從發行版實際的 VE、VF STEP 讀入柱徑 2.10 與 2.35 mm，沿用同一個無預壓、無端面摩擦的線彈性接觸模型。每型三組試算分為 0.27 和 0.34 mm 的閉合網格，以及 0.27 mm 的同幅反向情境。以 7 mm 半徑的切向相對間隙對照，不得把假設間隙當成列印補償、製造公差或實測值。

[pin_compare.py](pin_compare.py) 重讀九組 CSV 及 JSON，核對力矩與各柱分攤、每個間隙的極值、原始檔雜湊與主導的接觸順序，輸出 [比較資料](../03_analysis/grip/sharing/pin_comparison.json)。型號和盤別參考分件圖 K12、K17。這些情境只供分析，請另行驗收實物。

```powershell
& $py src/alt_sharing.py
& $py src/pin_compare.py
& $py src/workshop.py
```

[transfer.py](transfer.py) 用原 F61 兩個閉合網格加入兩個假想端面環帶，試算不同負載比例下的單側接觸。位置在 [transfer](../03_analysis/grip/sharing/transfer/)。先前無端面負載的結果為驗算基準。不得據此換算螺絲鎖緊值或將假設比例當成實測的摩擦效果。

## 6　運動模型與出版檢查

[運動模型說明](../04_cad/kinematics/README.md) 列出 URDF 的關節、單位及夾爪連動。兩份檔案可用於正向運動學和顯示，無控制器、碰撞或動力學。要重新讀取整套資料，請在研究副本中保留 02_mechanism/camera_space.json、03_analysis/reach 和 03_analysis/flat，並將 UH_TEMP 指到新建的模型暫存。以下使用額外的獨立讀取器。

```powershell
& $py -m pip install --no-deps -r src/requirements-urdf.txt
& $py src/urdf_model.py
& $py src/check_urdf.py
```

畫面檢查用 Playwright 與本機 Chrome，可指定 UH_BROWSER 的執行檔路徑。各項測試使用獨立暫存環境，網頁不向外部服務送出紀錄。網頁中的實測欄位保持空白。附圖的中文手冊用了 Windows 微軟正黑體、Consolas 和 Segoe UI。需要重新光線追蹤時，Mitsuba 的 UH_VARIANT 預設為 cuda_ad_rgb，請用相容設備。既有插圖在 04_cad/illustrations。

```powershell
& $py src/webtest.py all
& $py src/engtest.py --hd
& $py src/test_service.py --every
& $py src/angular_test.py
& $py src/worktest.py
& $py src/starttest.py
& $py src/partsheets.py --preview
& $py src/templates.py --preview
& $py src/guide.py --preview
```

預覽 PDF 在 UH_TEMP/guide。正式出稿依次執行 partsheets.py、templates.py、guide.py、papercheck.py、start.py。[分件圖](../Parts_1to1_zh-TW.pdf) 以已發行的 143 份 STL 計算俯視外框。投影使用 Manifold。另以 Shapely 逐三角形聯集，讀回 PDF 向量路徑核對尺寸和面積。盤面轉向和翻面記錄在 [parts_check.json](../04_cad/sections/parts_check.json)。[papercheck.py](papercheck.py) 同時檢查 A4 定位紙的比例和手冊內部連結。

核對手冊頁碼與書籤後才封裝。發布前執行 `python src/bundle.py 輸出路徑.zip`，會更新該副本的 QA.json 和 SHA256SUMS.txt。新版本需使用新的檔名，保留前一份簽核結果。

## 7　配色 J、藏線與數值複查

重建時請先製作六個基準專案。下列步驟使用其切片暫存及裝配模型，不讀取使用者的印表機或帳號。發行檔已包含計算結果。請在製作副本中操作，並使用與前文相同的工作目錄和環境。專案使用 [selection.json](selection.json) 的 L 和 F 選項，預設均為 J。色彩配置由 [hue_map.py](hue_map.py) 依件號決定。

### 7.1　製造檔與獨立重切

[duotone.py](duotone.py) 從基準工程分離物件、保留每個物件的組立變換、製程與修改器，再將整盤原點換成對應的 Bambu 盤格。每份工程以單一材料槽重存，隨後以另一個 Bambu Studio 行程重開，留下可編輯專案，切片機器碼只存在暫存目錄。主臂綠色件為握把及 8 片蓋，從臂紅色件為左右夾指及 16 片蓋。備用扣蓋亦依同樣規則。四個正式色檔合計 56 件。基準 11 盤與正式品不能重複計數。

若要單獨複查已交付的七個 J 版用檔，執行 [reslice_colors.py](reslice_colors.py) 即可。請將第一個路徑參數指向發行目錄以外、尚未建立的空白目的地。它比對零件、材料、溫度、層次、換料、機器與估計用量。已經存在的切片查核可用 --recheck 讀回。--resume 會從已完成的專案繼續。這個步驟只產生工作副本及獨立報告。

~~~powershell
& $py src/reslice_colors.py "$env:UH_TEMP/J 分色獨立重切"
~~~

若要從零製作新發行版，先完成前述的重建及試算。以下順序中的 Step、URDF、分盤、圖頁及報告都會改寫該製作副本。UH_ACTIVE_STUDIO 指向 UH_TEMP 下使用的 84 件主工程暫存名稱，重建預設為 final_studio。製作新版前另存原始核對結果。

~~~powershell
$env:UH_OVERLAY = 'H'
$env:UH_FLEX_REV = '2'
$env:UH_ACTIVE_STUDIO = 'final_studio'
& $py src/duotone.py
& $py src/reslice_colors.py "$env:UH_TEMP/J 分色獨立重切"
& $py src/compare_heights.py
& $py src/compare_heights.py --finish "$env:UH_TEMP/J 分色獨立重切"
& $py src/hue_loads.py
& $py src/step_color.py
& $py src/urdf_hues.py
~~~

[高度核對](../05_bambu/colors/reslice_colors.json) 把盤級高度序列和零件本體的特徵高度分開。支撐路徑會因重切略變，逐個比對本體涉及的 Z 值雜湊。兩次切片不是以檔案位元相等判定。重做時請同步更新實測報告，切勿把前次雜湊沿用至新工程。[質量及力矩](../03_analysis/colours/reconciliation.json) 從計入正向擠出量的線段重算。模型使用試件的實際切片估重，排除外緣與支撐，另列標準、較淺扣量、塑膠增重及加相機等情境。

### 7.2　重算可視性、間隙與拆支撐

[密度場重算](../03_analysis/volume/repeatability.json) 和 [獨立製造重建](../04_cad/production_rebuild.json) 對應前述基準計算。護蓋與交叉線束的額外數值檢查包括以下項目。

- [clear_bank.py](clear_bank.py) 對初篩通過姿態逐段檢查。執行 [clear_series.py](clear_series.py) 的 FL 選項會依序讀回兩臂 14 條同步示範。距離上限用來裁減遠離的查詢。上限值表示至少有該間隙。
- [snap_all.py](snap_all.py) 與 [snap_fitted](../03_analysis/snap_fitted/) 比對每一片線蓋。單元尖峰、區域值、每舌反力及網格細化結果均需保留。[transfer.py](transfer.py) 的接觸分攤假設另見手冊 F 章。
- [peel.py](peel.py) 從六個基準工程的暫存切片與 143 件列印 STL 計算支撐可達性。[j_support.py](j_support.py) 改讀分色版的實際路徑，合併未變更的工具、替換件、測試塊與斷電台架。對同一件的兩次切片不能假定支撐完全相同。

~~~powershell
& $py src/clear_bank.py FL
& $py src/clear_series.py FL
& $py src/peel.py
& $py src/peel.py --extra 0.28 F02 L02 F20 L50 L51 F30
& $py src/j_support.py
& $py src/peel_test.py --all
~~~

### 7.3　配色圖與離線操作

[hues.py](hues.py) 可依 A 至 M 的配置代號生成同視角圖。[final_hues.py](final_hues.py) 製作選定的 J 版視圖，使用與主模型一致的硬體和可拆蓋。後視圖左側是從動臂。圖集保留早期作為零件分組鍵的配色。分色頁、主組立互動、完整組立 STEP 與 URDF 採用 J 版。另一份安裝及分析用配色在主組立中可取消「J 雙色」切換。

~~~powershell
& $py src/hues.py ABCDEFGHIJKLM 20 duo8
& $py src/color_proofs.py
& $py src/final_hues.py
& $py src/browserpack.py --motion
& $py src/color_desk.py
& $py src/color_test.py
& $py src/gallery_test.py
& $py src/guide.py
& $py src/papercheck.py
& $py src/start.py
& $py src/starttest.py
~~~

[extra_checks.py](extra_checks.py) 與 [extended_qa.py](extended_qa.py) 由發行版的 [verify.py](verify.py) 載入。它們逐項核對原始切片報告、工程的 ZIP 內容、螺絲及修改器、分色和模型、線路檔與逐格距離、重切結果及圖集。重新設計後請另訂合理門檻，這套發行核對會拒絕與交付版本件數、原始模型或數值範圍不符的變更。

### 7.4　封裝與解壓後檢查

製造檔原始指令與硬體核對如前。合併發行前使用 [release_checks.py](release_checks.py) 確認顯示的支撐座標、各盤來源與最新力矩計算相符。它由完整驗證器呼叫。

- [print_bundle.py](print_bundle.py) 匯出列印用 ZIP。只在最上層放四個正式色檔，Trials 是試片，J016 是替換扣量，Extra 是其他選用件。
- [bundle.py](bundle.py) 產生完整工程 ZIP、SHA-256 和 QA 報告。原本的材料試驗、圖紙與三色基準版仍保留。
- [portable_check.py](portable_check.py) 讀取封裝及對應的 .sha256，解壓至指定的新目錄後核對檔案與瀏覽器介面。請使用與發行檔不同的輸出位置及新檔名。

~~~powershell
& $py src/print_bundle.py ../../UnseenHand_J_Print.zip
& $py src/bundle.py ../../UnseenHand_UH02H_J_Full.zip
& $py src/verify.py --zip ../../UnseenHand_UH02H_J_Full.zip
& $py src/portable_check.py ../../UnseenHand_J_Print.zip "$env:UH_TEMP/Check print"
& $py src/portable_check.py ../../UnseenHand_UH02H_J_Full.zip "$env:UH_TEMP/Check full"
~~~
