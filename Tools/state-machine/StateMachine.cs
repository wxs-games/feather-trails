// ============================================================================
// 【模板】泛型状态机：零 Unity 依赖，纯 C#，可直接用于任何项目（Unity / 控制台 / 服务端）。
// 复制到 <工程根>/Assets/Scripts/StateMachine/ 后由 Unity 编译。
// 用法与坑见同目录 StateMachineHandbook.md。
// ============================================================================
using System;

namespace GameFramework
{
    /// <summary>状态接口：状态本身应是无状态的（字段放 host 或状态实例外部）。</summary>
    public interface IState<T>
    {
        void OnEnter(T host);
        void OnUpdate(T host);
        void OnExit(T host);
    }

    /// <summary>
    /// 极简状态机：持有 host（被驱动对象）与当前状态，负责退出/进入的成对调用。
    ///
    /// 设计取舍：
    /// - 不缓存状态实例、不做状态栈、不做全局状态表 —— 保持最小，需要时再包一层。
    /// - ChangeState 对「同一实例重复切换」做短路，避免 OnEnter 反复执行
    ///   （表现层最常见的事故：动画被重置到第 0 帧）。
    /// </summary>
    public class StateMachine<T>
    {
        private readonly T host;
        private IState<T> currentState;

        /// <summary>当前状态（可能为 null，表示尚未进入任何状态）。</summary>
        public IState<T> Current => currentState;

        public StateMachine(T host)
        {
            this.host = host ?? throw new ArgumentNullException(nameof(host));
        }

        /// <summary>
        /// 切换状态：先 OnExit(旧) 再 OnEnter(新)。
        /// 传入 null 视为「退出当前状态」，之后 Tick 不再回调。
        /// </summary>
        public void ChangeState(IState<T> next)
        {
            if (ReferenceEquals(next, currentState)) return; // 防重复进入

            currentState?.OnExit(host);
            currentState = next;
            currentState?.OnEnter(host);
        }

        /// <summary>由宿主每帧调用（Unity 里放在 Update，固定帧逻辑放 FixedUpdate）。</summary>
        public void Tick()
        {
            currentState?.OnUpdate(host);
        }

        /// <summary>当前是否为指定状态实例。</summary>
        public bool Is(IState<T> state) => ReferenceEquals(currentState, state);
    }
}
