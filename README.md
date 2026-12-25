# twodfa-comp-lab — Độ phức tạp trạng thái của phép bù 2DFA ở quy mô nhỏ

Lab census exact (thư viện chuẩn Python, không phụ thuộc ngoài) cho câu hỏi:
một máy hữu hạn xác định hai chiều (2DFA) `n` trạng thái nhận ngôn ngữ `L`
thì phần bù của `L` cần bao nhiêu trạng thái — và đắt hơn bao nhiêu nếu máy
bù bắt buộc phải **dừng** trên mọi đầu vào thay vì được phép lặp?

Cảm hứng từ abstract arXiv:2612.39593 (Sudais Arif, nộp 23/12/2026), khẳng
định mọi 2DFA `n` trạng thái có máy bù tối đa `4n-3` trạng thái và luôn
dừng, và với `n >= 93` cận này chặt (bảng chữ cái của ví dụ tăng theo `n`;
một bước chứng minh dùng tính toán vét cạn trên hoán vị của năm phần tử).
Lab này **chỉ đọc abstract**: không tái lập chứng minh, construction hay số
liệu của tác giả. Mô hình, định nghĩa và mọi con số dưới đây là của lab tự
định nghĩa và tự kiểm chứng.

## Mô hình của lab

- Băng `|> w <|`: dấu mút trái, từ trên bảng chữ cái `k` ký tự, dấu mút phải.
- `n` trạng thái, trạng thái cuối duy nhất `n-1` (nhiều trạng thái cuối luôn
  gộp được thành một vì vào bất kỳ trạng thái cuối nào cũng chấp nhận ngay),
  bắt đầu ở trạng thái 0 trên dấu mút trái.
- Chuyển đổi `(trạng thái, ký tự) -> (trạng thái mới, di chuyển -1/+1)`. Vào
  trạng thái cuối ở bất cứ đâu trên băng là **chấp nhận**; đi ra ngoài dấu
  mút là **dừng-từ chối**; còn lại máy có thể **lặp** vô hạn. Kết quả trên
  một từ là ba trị: chấp nhận / từ chối / lặp.

## Ý tưởng cốt lõi: profile đoạn băng

Hành vi của một đoạn băng nén trọn thành **profile**: với mỗi lối vào
(phía, trạng thái), kết quả là chấp nhận / từ chối / lặp / thoát ra một phía
ở một trạng thái. Profile hợp thành được, profile của mọi từ tạo thành một
monoid hữu hạn duyệt bằng BFS, và cực tiểu hoá DFA thu được (đầu ra ba trị,
hoặc chiếu hai trị chấp nhận/không) cho **chữ ký canonical** của ngôn ngữ.
Phần bù realisable với `m` trạng thái khi và chỉ khi chữ ký đã lật nằm trong
census chữ ký của máy `m` trạng thái; phần bù **dừng** còn đòi chữ ký ba trị
đã lật (chấp nhận nơi máy gốc không, từ chối nơi máy gốc chấp nhận, không
lặp ở đâu) xuất hiện trong census máy dừng. Mọi quyết định đều exact, không
cắt độ dài từ.

## Phát hiện chính (benchmark 10 bảng)

- **Ở `n=2`, phần bù (được phép lặp) không bao giờ đắt hơn máy gốc** trong
  mọi census đã chạy: cả 4/12/40/132 ngôn ngữ với `k=1,2,3,4` đều có máy bù
  đúng 2 trạng thái, dù cận tổng quát cho phép tới `4n-3=5`. Bảng chữ cái
  lớn hơn không làm phần bù đắt hơn ở `n=2` — nó chỉ làm nhiều ngôn ngữ hơn.
- **Yêu cầu dừng mới là thứ đắt.** Phần bù dừng với 2 trạng thái chỉ có ở
  3/4 (`k=1`), 5/12 (`k=2`), 9/40 (`k=3`), 17/132 (`k=4`) ngôn ngữ; tỉ lệ
  sụp khi bảng chữ cái lớn. Với `k=2`, thêm một trạng thái là đủ: cả 12/12
  ngôn ngữ có phần bù dừng 3 trạng thái (census exact). Với `k=3`, tổng hợp
  heuristic tìm được máy bù dừng 3 trạng thái đã kiểm chứng exact cho 6/8
  ngôn ngữ khó lấy mẫu.
- **`n=3` là nơi phần bù bắt đầu đắt hơn máy gốc.** Với `k=1`: 11 ngôn ngữ,
  chi phí phần bù {2 trạng thái: 4, 3 trạng thái: 6, hơn 3: đúng 1} và ngôn
  ngữ khó duy nhất đó có máy bù 4 trạng thái (tổng hợp + kiểm chứng exact),
  nên chi phí của nó đúng bằng 4. Với `k=2` (census 1.679.616 máy, 924 ngôn
  ngữ): chỉ 484/924 ngôn ngữ có phần bù 3 trạng thái, và chỉ 199/924 có phần
  bù **dừng** 3 trạng thái. Cận `4n-3=9` còn rất xa ở quy mô này, nhưng
  hướng tăng đã rõ: gần nửa số ngôn ngữ cần hơn `n` trạng thái cho phần bù.
- **Ngôn ngữ khó thì nhiều, máy khó thì hiếm.** Dù 440/924 ngôn ngữ `n=3,k=2`
  cần phần bù hơn 3 trạng thái, máy ngẫu nhiên gần như không bao giờ sinh ra
  chúng (1/400 lần rút trong một lần chạy): census theo ngôn ngữ và lấy mẫu
  theo máy cho hai bức tranh ngược nhau. Sáu ngôn ngữ khó lấy đều từ census:
  tổng hợp heuristic tìm được máy bù đã kiểm chứng exact cho 5/6 ở
  `m=4,4,5,6,7`, một ngôn ngữ không tìm thấy tới `m=7` (thất bại của
  heuristic, không phải cận dưới; cận tổng quát là 9).
- **Lặp là hiện tượng phổ biến nhưng không áp đảo.** Tỉ lệ máy lặp trên ít
  nhất một từ: 10,9% (`n=2,k=1`) tới 21,6% (`n=3,k=2`). Số chữ ký ba trị lớn
  hơn hẳn số ngôn ngữ (3.283 so 924 ở `n=3,k=2`): cùng một ngôn ngữ có nhiều
  cách chia phần không-chấp-nhận thành từ chối/lặp, và chính cách chia đó
  quyết định giá của phần bù dừng.
- **Monoid profile nhỏ ở census, phình nhanh ở máy ngẫu nhiên lớn.** Census
  `n=3,k=2`: trung bình 8,05 profile, tối đa 25. Máy ngẫu nhiên `k=2`:
  trung bình 14,6 (`n=4`), 25,8 (`n=5`), 38,9 (`n=6`), 71,6 (`n=8`), tối đa
  1.185 ở `n=8` — chữ ký canonical vẫn quyết định được tương đương exact ở
  các cỡ này, nhưng census toàn bộ thì không còn khả thi từ `n=4`.
- **Profile hoán vị rất hiếm ngoài construction chuyên dụng.** Hoán vị cảm
  sinh trên các trạng thái không-cuối bởi profile của một từ: census
  `n=3,k=1` chỉ 2.592/46.656 máy sinh nhóm cấp 2, còn lại nhóm tầm thường.
  Máy ngẫu nhiên `k=2`: nhóm lớn nhất thấy được cấp 3 (`n=4`, trong `S_3` cấp
  6), cấp 3 (`n=5`, trong `S_4` cấp 24), cấp 6 (`n=6`, trong `S_5` cấp 120)
  trên 400 máy mỗi cỡ — không máy nào chạm nhóm đối xứng đầy đủ. Cơ chế
  "máy bù phải biểu diễn hoán vị" của abstract, nếu đúng, sống ở các máy
  được dựng riêng chứ không ở máy điển hình.
- **Census nhóm con `S_5` exact** (bước vét cạn hoán vị năm phần tử của
  abstract gợi ý kiểm tra này): 156 nhóm con, 19 lớp liên hợp, 20 nhóm con
  truyền dẫn (transitive), 22 nhóm con cực đại thực sự, nhóm con chuẩn tắc
  chỉ có cấp 1, 60 (`A_5`), 120. Phân bố cấp:
  {1:1, 2:25, 3:10, 4:35, 5:6, 6:30, 8:15, 10:6, 12:15, 20:6, 24:5, 60:1,
  120:1}.
- **Chuỗi cắt (crossing) ngắn ở thực tế.** Trên máy/từ ngẫu nhiên, số lần
  đầu đọc cắt một biên băng tối đa thấy được là 1 (`n=2`), 2 (`n=3`), 4
  (`n=4`), 4 (`n=5`), 5 (`n=6`) so trần hiển nhiên `2n`; tỉ lệ lặp
  9,9–18,4% tuỳ `n`.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 18 test
python3 -u -m benchmarks.bench             # 10 bảng benchmark
```

Benchmark chạy vài phút: census `n=3,k=2` (1.679.616 máy) chiếm phần lớn
thời gian. Test đối chiếu profile với mô phỏng trực tiếp, chữ ký với mô
phỏng trên mọi từ ngắn, census nhỏ với số đếm độc lập, và census nhóm con
`S_5` với số cổ điển 156.

## Giới hạn

- Census exact chỉ tới `n=3` (và `n=2` với `k<=4`); chi phí phần bù exact
  chỉ quyết được trong phạm vi `m` đã census. Ngoài phạm vi đó, tổng hợp
  heuristic chỉ cho cận trên khi tìm thấy (mọi máy tìm được đều kiểm chứng
  exact bằng chữ ký), không chứng minh được cận dưới.
- Mô hình của lab tự định nghĩa (một trạng thái cuối, ra ngoài dấu mút là
  dừng-từ chối, không có di chuyển đứng yên); nó gần mô hình
  Geffert–Mereghetti–Pighizzini mà abstract nhắc nhưng không khẳng định
  trùng khớp từng chi tiết, nên số liệu không so trực tiếp được với cận
  `4n-3` hay ngưỡng `n>=93` của tác giả.
- Chưa đọc toàn văn: construction máy bù `4n-3`, họ ngôn ngữ chặt và vai trò
  chính xác của tính toán hoán vị năm phần tử chưa được mô phỏng.

## English summary

Exact census of two-way deterministic finite automata and the state
complexity of complementing them, via segment profiles (crossing behaviour)
compressed into canonical three-valued signatures (accept/reject/loop).
Inspired only by the abstract of arXiv:2612.39593. Findings: at `n=2` the
(looping-allowed) complement never costs more than the original machine for
alphabet sizes 1-4, but a *halting* complement is expensive (only 17/132
languages at alphabet size 4 have a halting 2-state complement); at `n=3`,
alphabet 2 (1,679,616 machines, 924 languages) only 484/924 languages have
a 3-state complement and 199/924 a halting one, yet random machines almost
never generate the hard languages; permutation profiles are rare outside
specially built machines; an exhaustive census gives 156 subgroups of `S_5`
in 19 conjugacy classes.

## Giấy phép

MIT — xem `LICENSE`.
