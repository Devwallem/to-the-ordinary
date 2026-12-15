# Two ways to count a day

[Chapter 8](../chapters/en/08.md) · [Nine rows of inputs](time.csv) · [Calculation](time.py) · [中文](#一天里的两本账)

How different does a working day look when unpaid work counts? Here is the reconstruction behind the time-use chart. The underlying survey is the third national time-use survey of China, published on 31 October 2024.

## Reproduce the estimates

From the repository root, run `python3 study/time.py`. The script uses the Python standard library. All values are minutes per resident per day. M and F follow the survey's published groups.

| Activity | M | F | F minus M |
| --- | ---: | ---: | ---: |
| Paid work | 243.208 | 169.335 | −73.873 |
| Unpaid work | 75.600 | 175.351 | +99.751 |
| Paid plus unpaid | 318.808 | 344.686 | +25.878 |
| Discretionary time | 211.792 | 196.142 | −15.650 |

For each group, multiply time among participants by the participation rate. That counts zero minutes on days without the activity. For example, the women who took part in unpaid work averaged 209 minutes. The participation rate was 83.9%. The mean for the whole group is therefore approximately 209 × 0.839 = 175.351 minutes. Only after this adjustment do we add paid and unpaid work. The two sets of participants can overlap.

- [Bulletin 1](https://www.stats.gov.cn/sj/zxfb/202410/t20241031_1957217.html) describes the sample of about 107,000 residents aged six and over. Each recorded one weekday and one weekend day in 15-minute intervals in May 2024.
- [Bulletin 2](https://www.stats.gov.cn/sj/zxfb/202410/t20241031_1957216.html) defines the domains, gives the published population averages and describes the weekday and weekend weights of 5/7 and 2/7. The broader category of employment activities includes unpaid internships. The calculation uses the paid-work domain.
- [Bulletin 3](https://www.stats.gov.cn/sj/zxfb/202410/t20241031_1957215.html) supplies participation rates and time among participants in tables 1 and 2.

## What the numbers leave out

The inputs are rounded to minutes and tenths of a percentage point. Under rounding alone the estimated difference in combined work spans roughly 24.04 to 27.72 minutes. The interval excludes sampling, diary, weighting and classification errors. For a check, the reconstructed national mean of 204.54 discretionary minutes is compatible with the published 204 minutes once rounding of the inputs is allowed for.

Unpaid work covers shopping, volunteering and other activities as well as care. The estimates describe groups of residents, children included. They cannot tell us how any particular household divides its work, what caused the difference, or whether someone could promise a friend an uninterrupted evening.

---

# 一天里的两本账

[回到第八章](../chapters/zh/08.md) · [公报录入值](time.csv) · [复算脚本](time.py)

假如只看有酬劳动，男女两组每天的时间相差多少？把无酬劳动也算进去，差距往哪个方向走？读者可以用下面九行公开数据复算书中的图。这里呈现的是作者从公报估出的近似均值。

## 数据从哪里来

中国国家统计局 2024 年 10 月 31 日《第三次全国时间利用调查公报》。

- [第一号，第一至五节](https://www.stats.gov.cn/sj/zxfb/202410/t20241031_1957217.html)说明抽样、对象和记录方法。调查覆盖约 10.7 万名 6 周岁及以上居民。每人记录一个工作周中的平日和一个周末日，以 15 分钟为间隔。调查时间为 2024 年 5 月 11 日至 31 日。
- [第二号，表 1 与注 1、3、5–9](https://www.stats.gov.cn/sj/zxfb/202410/t20241031_1957216.html)给出全体居民按活动领域计算的均值及口径。两份日志按 5/7 和 2/7 加权。这里使用“领域”数据。“劳动就业活动”大类另含无酬实习等，不能直接代替“有酬劳动领域”。
- [第三号，表 1、表 2](https://www.stats.gov.cn/sj/zxfb/202410/t20241031_1957215.html)给出按性别划分的参与者平均用时和活动参与率。组别沿用公布的男、女两组。

## 计算

若以同一批加权人日为分母，把没有参加某项活动的人日记作零，组内人均用时就等于参与者平均用时乘以参与率。用公报取整后的两列估算，得到下表。小时已换成分钟。末列只供核对。

| 活动领域 | 组别 | 参与者分钟 | 参与率 | 复算分钟 | 公报全体均值 |
| --- | --- | ---: | ---: | ---: | ---: |
| 有酬劳动 | 合计 | 383 | 54.1% | 207.203 | 207 |
| | 男 | 404 | 60.2% | 243.208 | |
| | 女 | 355 | 47.7% | 169.335 | |
| 无酬劳动 | 合计 | 165 | 75.6% | 124.740 | 125 |
| | 男 | 112 | 67.5% | 75.600 | |
| | 女 | 209 | 83.9% | 175.351 | |
| 个人自由支配活动 | 合计 | 210 | 97.4% | 204.540 | 204 |
| | 男 | 217 | 97.6% | 211.792 | |
| | 女 | 202 | 97.1% | 196.142 | |

例如，女性无酬劳动参与者平均用时 3 小时 29 分钟，约合 209 分钟。209 × 83.9% ≈ 175 分钟。男性相应为 112 × 67.5% ≈ 76 分钟。先用未取整的乘积相减，差约 100 分钟。若只在参与者之间相减，得到的是 97 分钟，回答了另一个问题。

两项劳动的组均值可以相加，同一个人可能两项都参与。把两类活动的参与者平均时间直接相加，会混用分母。女性两项合计约 345 分钟，男性约 319 分钟。先算差再取整，女性多约 26 分钟。个人自由支配活动单独比较，女性少约 16 分钟。还有学习、交通和生理必需活动等领域，两个差额无需相等。

## 结果能说明多少

在本目录运行 `python3 time.py`，无需安装第三方库。假设参与者分钟与百分比分别四舍五入到整分钟和 0.1 个百分点，脚本给出由末位舍入单独造成的范围。两类劳动合计之差约在 24.04 至 27.72 分钟之间。这只是在检验取整能否颠倒差额方向。它不包含抽样、记录、加权和分类中的不确定性，不能用作统计置信区间。全国个人自由支配活动复算得 204.54 分钟，和公报的 204 分钟相容，显示用已取整数据回算有误差。

无酬劳动还包括购物、无酬实习和公益志愿活动等。这里没有区分年龄结构、就业状态、家庭成员关系或照护强度。不能把数字说成每对夫妻的分工、某个成年劳动者的处境、性别的因果效应或 AI 带来的变化。日志记录用时，无法直接衡量谁必须随时待命、谁能提前许诺一个完整的晚上。
