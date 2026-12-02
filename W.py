import numpy as np
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="적분으로 보는 만보기 원리", page_icon="👣", layout="wide")

st.title("👣 적분을 활용한 만보기의 걸음 수 측정 원리")
st.caption("걸음 발생 빈도의 누적과 적분의 관계를 중심으로")


# ---------------------------------------------------------------
# 공통 함수
# ---------------------------------------------------------------
def trapezoid(y, x):
    """사다리꼴 공식으로 수치적분 (numpy 버전에 상관없이 동작)"""
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def make_freq(model, a, b, period):
    """걸음 발생 빈도 f(t) [걸음/초]와 해석적 누적 N(t)를 반환"""
    if model == "일정 (f(t) = a)":
        f = lambda t: a + 0 * t
        F = lambda t: a * t
        latex_f = rf"f(t) = {a:g}"
    elif model == "선형 증가 (f(t) = a + bt)":
        f = lambda t: a + b * t
        F = lambda t: a * t + b * t**2 / 2
        latex_f = rf"f(t) = {a:g} + {b:g}t"
    else:  # 사인형 변동
        w = 2 * np.pi / period
        f = lambda t: a + b * np.sin(w * t)
        F = lambda t: a * t + (b / w) * (1 - np.cos(w * t))
        latex_f = rf"f(t) = {a:g} + {b:g}\sin\left(\frac{{2\pi}}{{{period:g}}}t\right)"
    return f, F, latex_f


# ---------------------------------------------------------------
# 사이드바: 모델 설정
# ---------------------------------------------------------------
st.sidebar.header("⚙️ 걸음 발생 빈도 f(t) 설정")
model = st.sidebar.radio(
    "모델 선택",
    ["일정 (f(t) = a)", "선형 증가 (f(t) = a + bt)", "사인형 변동 (f(t) = a + b·sin)"],
    help="보고서에서는 '일정' 모델을 사용했고, 한계점에서 제시한 '시간에 따라 변하는 함수'는 나머지 두 모델로 확인할 수 있어요.",
)
T = st.sidebar.slider("측정 시간 T (초)", 1.0, 30.0, 5.0, 0.5)
a = st.sidebar.slider("기본 걸음 빈도 a (걸음/초)", 0.5, 4.0, 2.0, 0.1)

b, period = 0.0, 4.0
if model.startswith("선형"):
    b = st.sidebar.slider("증가율 b (걸음/초²)", 0.0, 0.5, 0.1, 0.01)
elif model.startswith("사인형"):
    b = st.sidebar.slider("변동 폭 b (걸음/초)", 0.0, 2.0, 0.8, 0.1)
    period = st.sidebar.slider("변동 주기 (초)", 2.0, 20.0, 8.0, 1.0)

f, F, latex_f = make_freq(model, a, b, period)
total_exact = F(T)

tab1, tab2, tab3 = st.tabs(
    ["① 정적분 = 누적 걸음 수", "② 리만 합으로 보는 누적", "③ 가속도 센서 시뮬레이션"]
)

# ===============================================================
# 탭 1: 정적분과 누적 걸음 수
# ===============================================================
with tab1:
    st.subheader("걸음 발생 빈도를 적분하면 총걸음 수")
    st.markdown(
        "걸음 발생 빈도 $f(t)$는 **1초 동안 걷는 걸음 수**입니다. "
        "이를 시간에 대해 적분하면 구간 동안 **누적된 총걸음 수**가 됩니다."
    )
    st.latex(latex_f)
    st.latex(r"N = \int_{0}^{T} f(t)\,dt")

    if model.startswith("일정"):
        st.latex(rf"N = \int_0^{{{T:g}}} {a:g}\,dt = \Big[{a:g}t\Big]_0^{{{T:g}}} = {total_exact:g}")
    else:
        st.latex(rf"N = \int_0^{{{T:g}}} f(t)\,dt \approx {total_exact:.2f}")

    st.success(f"✅ {T:g}초 동안의 총걸음 수 ≈ **{total_exact:.1f} 걸음**")

    t = np.linspace(0, T, 500)
    N_t = F(t)

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("f(t): 걸음 발생 빈도 (색칠한 넓이 = 총걸음 수)", "N(t): 누적 걸음 수"),
    )
    fig.add_trace(go.Scatter(x=t, y=f(t), fill="tozeroy", name="f(t)",
                             line=dict(color="#2a78d4")), row=1, col=1)
    fig.add_trace(go.Scatter(x=t, y=N_t, name="N(t)",
                             line=dict(color="#e0572a", width=3)), row=1, col=2)
    fig.update_xaxes(title_text="시간 t (초)")
    fig.update_yaxes(title_text="걸음/초", row=1, col=1)
    fig.update_yaxes(title_text="걸음", row=1, col=2)
    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "💡 **핵심 관계**: 왼쪽 그래프의 색칠한 넓이가 오른쪽 그래프의 끝값(T일 때 N)과 같습니다. "
        "즉, $N(t)$는 $f(t)$의 부정적분이고, $N'(t) = f(t)$ 입니다. "
        "(미적분의 기본정리)"
    )

# ===============================================================
# 탭 2: 리만 합
# ===============================================================
with tab2:
    st.subheader("만보기는 실제로 '조금씩 더하는' 방식으로 동작합니다")
    st.markdown(
        "만보기는 시간을 아주 짧게 쪼개서 그 순간 발생한 걸음을 계속 더합니다. "
        "이것이 바로 **리만 합**이고, 쪼개는 간격이 0에 가까워질수록 정적분 값에 가까워집니다."
    )
    n = st.slider("구간 분할 개수 n", 1, 100, 5)

    dt = T / n
    t_left = np.arange(n) * dt
    heights = f(t_left)  # 좌합
    riemann = float(np.sum(heights * dt))

    t_fine = np.linspace(0, T, 500)
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(x=t_left + dt / 2, y=heights, width=dt, name="구간별 f(t)·Δt",
                          marker=dict(color="rgba(42,120,212,0.45)",
                                      line=dict(color="#2a78d4", width=1))))
    fig2.add_trace(go.Scatter(x=t_fine, y=f(t_fine), name="f(t)",
                              line=dict(color="#e0572a", width=3)))
    fig2.update_layout(height=380, xaxis_title="시간 t (초)", yaxis_title="걸음/초")
    st.plotly_chart(fig2, use_container_width=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("리만 합 (근삿값)", f"{riemann:.2f} 걸음")
    c2.metric("정적분 (참값)", f"{total_exact:.2f} 걸음")
    c3.metric("오차", f"{abs(total_exact - riemann):.3f} 걸음")
    st.latex(r"N \approx \sum_{k=0}^{n-1} f(t_k)\,\Delta t \;\xrightarrow{\;n\to\infty\;}\; \int_0^T f(t)\,dt")

    ns = np.arange(1, 101)
    errs = [abs(total_exact - np.sum(f(np.arange(k) * T / k) * T / k)) for k in ns]
    fig3 = go.Figure(go.Scatter(x=ns, y=errs, mode="lines", line=dict(color="#5b8c3a")))
    fig3.update_layout(height=280, title="분할 개수 n에 따른 오차", xaxis_title="n", yaxis_title="오차 (걸음)")
    st.plotly_chart(fig3, use_container_width=True)

# ===============================================================
# 탭 3: 센서 시뮬레이션
# ===============================================================
with tab3:
    st.subheader("가속도 센서 신호에서 걸음을 세어 누적하기")
    st.markdown(
        "걸음 빈도 $f(t)$를 적분한 값 $\\int f\\,dt$는 '지금까지 몇 걸음째인가'를 뜻하므로, "
        "한 걸음마다 가속도 신호가 한 번씩 출렁이는 **위상**으로 나타납니다.  \n"
        "$a(t) = g + A\\sin\\!\\big(2\\pi\\int_0^t f(s)\\,ds\\big) + \\text{잡음}$"
    )

    col1, col2, col3 = st.columns(3)
    amp = col1.slider("걸음 진폭 A (m/s²)", 1.0, 6.0, 3.0, 0.5)
    noise = col2.slider("잡음 크기 (m/s²)", 0.0, 2.0, 0.5, 0.1)
    thr = col3.slider("걸음 판단 기준값 (m/s²)", 0.5, 5.0, 2.0, 0.5)
    seed = st.number_input("난수 시드", 0, 9999, 42)

    fs = 100  # 샘플링 주파수 (Hz)
    ts = np.arange(0, T, 1 / fs)
    rng = np.random.default_rng(int(seed))

    phase = 2 * np.pi * F(ts)  # 빈도의 적분 → 위상
    g = 9.8
    acc = g + amp * np.sin(phase) + rng.normal(0, noise, ts.size)

    # 피크 검출: 기준값 이상 + 국소 최댓값 + 최소 간격(0.25초)
    dev = acc - g
    min_gap = int(0.25 * fs)
    peaks, last = [], -min_gap
    for i in range(1, len(dev) - 1):
        if dev[i] > thr and dev[i] >= dev[i - 1] and dev[i] > dev[i + 1] and i - last >= min_gap:
            peaks.append(i)
            last = i
    peaks = np.array(peaks, dtype=int)

    step_count = np.zeros_like(ts)
    for p in peaks:
        step_count[p:] += 1  # 걸음 신호를 누적

    fig4 = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
        subplot_titles=("가속도 센서 신호 (● = 걸음으로 판단)", "누적 걸음 수 (만보기 화면의 숫자)"),
    )
    fig4.add_trace(go.Scatter(x=ts, y=acc, line=dict(color="#2a78d4", width=1), name="가속도"), row=1, col=1)
    fig4.add_hline(y=g + thr, line_dash="dash", line_color="gray", row=1, col=1)
    fig4.add_trace(go.Scatter(x=ts[peaks], y=acc[peaks], mode="markers",
                              marker=dict(color="#e0572a", size=9), name="걸음"), row=1, col=1)
    fig4.add_trace(go.Scatter(x=ts, y=step_count, line=dict(color="#e0572a", width=3, shape="hv"),
                              name="센서 누적"), row=2, col=1)
    fig4.add_trace(go.Scatter(x=ts, y=F(ts), line=dict(color="#5b8c3a", dash="dot"),
                              name="적분(이론값)"), row=2, col=1)
    fig4.update_xaxes(title_text="시간 t (초)", row=2, col=1)
    fig4.update_yaxes(title_text="m/s²", row=1, col=1)
    fig4.update_yaxes(title_text="걸음", row=2, col=1)
    fig4.update_layout(height=620)
    st.plotly_chart(fig4, use_container_width=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("센서가 센 걸음 수", f"{len(peaks)} 걸음")
    c2.metric("적분 이론값", f"{total_exact:.1f} 걸음")
    c3.metric("차이", f"{len(peaks) - total_exact:+.1f} 걸음")
    st.caption(
        "잡음이 크거나 기준값이 부적절하면 걸음을 놓치거나 잘못 세어 이론값과 차이가 생깁니다. "
        "실제 만보기가 필터링과 보정 알고리즘을 쓰는 이유입니다."
    )

# ---------------------------------------------------------------
# 하단: 한계와 확장
# ---------------------------------------------------------------
with st.expander("📌 탐구의 한계 및 확장 방향"):
    st.markdown(
        """
- 보고서의 기본 모델은 **일정한 빈도(초당 2걸음)** 를 가정했기 때문에 실제 보행 속도 변화를 반영하지 못합니다.
- 이 앱의 **선형 증가 / 사인형 변동** 모델은 '시간에 따라 변하는 f(t)'로 모델을 확장한 예시입니다.
- 걸음 수는 정수인데 적분 값은 실수이므로, 적분은 **평균적인 누적량**을 알려 주는 모델이라는 점도 함께 생각해 볼 수 있습니다.
- 실제 만보기는 센서 잡음 제거(필터), 기준값 설정, 최소 걸음 간격 등의 알고리즘을 함께 사용합니다.
        """
    )
