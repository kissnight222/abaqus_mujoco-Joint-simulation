from pathlib import Path
import numpy as np,csv,io,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei'],'axes.unicode_minus':False,'font.size':11})
modes=['mpc','kinematic','distributing'];names=['MPC BEAM','Kinematic','Distributing'];C=['#345aa4','#dc8b30','#008879']
A=[np.genfromtxt(root/m/'history.csv',delimiter=',',names=True) for m in modes]
def e(a,k):return a['Assembly_Assembly1_'+k]
rows=[]
for m,a in zip(modes,A):
 en=e(a,'ETOTAL');en0=en[0]
 rows.append([m,max(a['800_RF3']),a['t'][a['800_RF3'].argmax()]*1000,1000*min(a['900_U3']),a['900_V3'][-1],e(a,'ALLKE')[-1],e(a,'ALLSE')[-1],e(a,'ALLFD')[-1],e(a,'ALLVD')[-1],max(abs(e(a,'ALLCW'))),100*max(abs(en-en0))/en0,100*(en[-1]-en0)/en0])
cols=['mode','peak_N','peak_ms','min_RP_mm','final_v_mps','final_KE_J','final_SE_J','final_FD_J','final_VD_J','max_abs_CW_J','max_ETOTAL_drift_pct','final_ETOTAL_drift_pct']
with open(root/'summary.csv','w',newline='') as fp:
 w=csv.writer(fp);w.writerow(cols);w.writerows(rows)
fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
for j,a in enumerate(A):
 t=a['t']*1000
 for ax,y in zip(axes.flat,[a['800_RF3'],(e(a,'ETOTAL')-e(a,'ETOTAL')[0])/e(a,'ETOTAL')[0]*100,e(a,'ALLSE'),e(a,'ALLCW')]):
  ax.plot(t,y,color=C[j],ls='--' if j==1 else '-',lw=2.5 if j==0 else 1.6,label=names[j])
for ax,title in zip(axes.flat,['地面法向力 / N','总能量相对初值变化 / %','弹性应变能 ALLSE / J','约束罚功 ALLCW / J']):
 ax.set_title(title);ax.set_xlabel('时间 / ms');ax.grid(alpha=.2);ax.set_xlim(0,20)
axes[0,0].legend();fig.savefig(root/'comparison.png',dpi=155)
buf=io.StringIO();fig.savefig(buf,format='svg');svg=buf.getvalue();svg=svg[svg.index('<svg'):]
assert all(np.array_equal(A[0][n],A[1][n]) for n in A[0].dtype.names)
# final top in-plane span
for m in modes:
 u=json.loads((root/m/'final_u.json').read_text())
 print(m,'top X displacement range mm',np.ptp([u[str(i)][0] for i in range(325,406)])*1000)
heads=['指标','MPC BEAM','Kinematic','Distributing']
labels=['冲击峰值 N','峰值时刻 ms','参考点最大下移 mm','末态参考点竖向速度 m/s','末态动能 J','末态应变能 J','末态摩擦耗散 J','末态黏性耗散 J','最大约束罚功绝对值 J','总能量最大漂移 %','总能量末值漂移 %']
table='<table><tr>'+''.join('<th>'+x+'</th>' for x in heads)+'</tr>'
for i,l in enumerate(labels,1):
 table+='<tr><td>'+l+'</td>'+''.join('<td>'+('%.3e'%r[i] if i==9 else '%.6f'%r[i])+'</td>' for r in rows)+'</tr>'
table+='</table>'
s="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>显式碰撞中的连接约束能量对照</title><style>body{max-width:1050px;margin:0 auto;padding:22px;background:#edf3f5;color:#1d394a;font:16px/1.75 'Microsoft YaHei',sans-serif}section{background:white;border:1px solid #d6e5e9;padding:22px;border-radius:13px;margin:18px 0}h1{font-size:30px}h2{font-size:21px}svg{width:100%;height:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:14px}th,td{padding:8px;border-bottom:1px solid #dce7eb;text-align:right}th:first-child,td:first-child{text-align:left}.scroll{overflow:auto}.note{padding:14px;background:#e0f4eb;border-left:4px solid #008575}code{font-size:14px}small{color:#536e7b}</style>
<h1>显式碰撞中的连接约束能量对照</h1><p>Abaqus/Explicit 2024 · 相同模型，只改变顶面与参考点的连接 · 三组均实际完成求解</p>
<section><h2>结论</h2><p>本例 MPC BEAM 与 Kinematic 的全部历史输出逐值一致。Distributing 的冲击峰值降低约 10.1%，同时允许顶面发生局部变形，其碰撞响应不同。三组约束罚功几乎为零，能量平衡均保持在较小误差范围内。</p><div class=note>DCOUP3D 的兼容性工况在预处理失败。日志明确提示 “THE DISTRIBUTINGCOUPLING KEYWORD IS NOT AVAILABLE IN Abaqus/Explicit”。它没有有效的显式能量曲线，未纳入三组统计。</div></section>
<section><h2>模型与边界</h2><p>40 × 40 × 20 mm 线弹性块，256 个 C3D8 实体单元，密度 1000 kg/m³，质量 0.032 kg，弹性模量 1 MPa，泊松比 0.3。顶面中心上方 10 mm 的参考点集中质量为 0.2 kg，各轴转动惯量 5×10⁻⁵ kg·m²。</p><p>初始离地 0.2 mm，全模型以 1 m/s 竖直向下运动。无重力、无主动驱动、无额外运动约束。刚性地面固定，摩擦系数 0.2，线性压力斜率 10⁹ Pa/m。显式固定步长 1 μs，计算 20 ms，每步输出历史数据。</p><p>顶面 81 个节点在三组完全相同。MPC 组逐节点用 BEAM 连接参考点；Kinematic 组耦合自由度 1–6；Distributing 组使用节点表面、相同节点权重和 Continuum distributing，自由度 1–6。没有建立额外的球铰，目的是先分离研究载荷分配连接的影响。</p></section>
<section><h2>时程对照</h2>SVGFIG</section>
<section><h2>全量统计</h2><div class=scroll>TABLEHERE</div><p>初始总动能均为 0.116 J，总质量均为 0.232 kg。总能量漂移按 ETOTAL 相对初值计算。参考点末速并非整个弹性块的质心回弹速度。</p></section>
<section><h2>怎样理解能量差异</h2><p>三组 ALLAE、ALLMW、ALLWK 都为零；Distributing 的最大 |ALLCW| 仅约 2.76×10⁻¹⁴ J。这里没有观察到连接约束产生显著的数值耗能。应变能、动能、摩擦和黏性耗散随连接方式改变，因为允许的局部运动不同。</p><p>接触罚功 ALLPW 的最大绝对值分别约为 0.00801、0.00801、0.00673 J。它与接触算法相关，不能算作连接器耗能。ALLVD 来自本模型保留的显式默认数值体黏性，未另定义材料阻尼。总能量核查直接读取求解器 ETOTAL，避免对能量分项重复求和。</p><p>Distributing 的末态应变能较高，说明碰撞之后弹性块中仍有较多振动能。其参考点末速较低，不能直接判为能量丢失。三组状态文件报告的初始质量、质心及惯量一致，本例没有发现质量被增加的证据。</p></section>
<section><h2>对球头铰建模的建议</h2><p>若连接区域代表刚性端板或非常刚的安装座，可使用 MPC BEAM 或 Kinematic。若需要连接区域保留局部变形，可使用 Distributing。两侧之间再通过两个重合但不合并的参考点及 JOIN 定义球铰。</p><p>不能为了能量曲线更平滑而直接把柔性连接换成刚性连接。应先确认真实结构在该承载区域的变形是否可以忽略。此算例只有单个耦合区域和正向撞击，不能证明复杂模型中所有 MPC 与 Kinematic 都等价，也不能覆盖重叠耦合、偏心大转动或球面真实接触。</p></section><small>输入文件、ODB、逐步历史 CSV 与运行脚本保存在同目录。模型为独立示例，没有修改机器人原模型。</small></html>"""
(root/'report.html').write_text(s.replace('SVGFIG',svg).replace('TABLEHERE',table),encoding='utf8')
print('written report and summary')
