# GIS Agent Console

## 项目目标
本项目旨在构建一个基于 GIS 与 Agent 的智能控制台。

## 数据源与坐标系说明
- **数据来源**:高德地图开放平台(Geocoding API)。
- **坐标系声明**:本项目获取的所有 POI 经纬度数据，均为 **GCJ-02(火星坐标系)**。
- **❗重要提醒**：GCJ-02 与 WGS84(GPS原始坐标) 存在 300-600 米左右的非线性偏移。若需叠加到 OSM、天地图或 CGCS2000 底图上，请务必先进行坐标转换，切勿直接混用。
- **数据字段**:输出 CSV 文件包含 '地名','经度','纬度','crs' 四列，其中 'crs' 列明确标注为 'GSJ-02'。

## 运行方式
1. 安装依赖:'pip install requests python-dotenv'
2. 在根目录创建 '.env' 文件，填入 'AMAP_KEY'=你的高德Key'
3. 运行脚本:'python geocode.py'
