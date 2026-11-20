using UnityEngine;

namespace CasualPrototype.Core
{
    /// <summary>
    /// 跳跃攻击动画与落点预警的时序同步：
    /// 起跳时刻（_takeoffTime）在落点显示预警圈，滞空期间倒计时推进，落地时刻（_landTime）fill 满（圈随配置自动隐藏）。
    /// 时序参数来自 Buffalo_Jump_Attack_Trial（v09）root 位移曲线分析：起跳 0.60s / 落地 1.333s / 滞空 0.733s / 水平位移 2.2m。
    /// 真实战斗接入时由敌人 AI 设置 _landingOffset 为指向玩家的方向向量。
    /// </summary>
    public sealed class LandingWarnFxJumpSync : MonoBehaviour
    {
        [Header("引用")]
        [SerializeField]
        private Animator _animator;

        [SerializeField]
        private LandingWarnFxView _view;

        [Header("动画时序（秒，来自 v09 曲线分析）")]
        [Tooltip("起跳时刻：此瞬间显示预警圈")]
        [SerializeField]
        private float _takeoffTime = 0.60f;

        [Tooltip("落地时刻：此瞬间倒计时归零（fill 满）")]
        [SerializeField]
        private float _landTime = 1.333f;

        [Tooltip("动画总时长（秒）")]
        [SerializeField]
        private float _clipLength = 1.6f;

        [Tooltip("层 0 动画状态名")]
        [SerializeField]
        private string _stateName = "JumpAttack";

        [Header("落点")]
        [Tooltip("落点相对牛根节点的世界偏移（跳跃水平位移终点）")]
        [SerializeField]
        private Vector3 _landingOffset = new Vector3(0f, 0f, 2.2f);

        [Header("演示循环")]
        [Tooltip("动画播完后等待秒数重播；<=0 表示不循环")]
        [SerializeField]
        private float _restartDelay = 0.8f;

        private int _stateHash;
        private bool _warnShown;
        private bool _waitingRestart;
        private float _restartTimer;

        private void Awake()
        {
            _stateHash = Animator.StringToHash(_stateName);
        }

        private void Update()
        {
            if (_animator == null || _view == null)
            {
                return;
            }

            var state = _animator.GetCurrentAnimatorStateInfo(0);
            if (state.shortNameHash != _stateHash)
            {
                return;
            }

            if (_waitingRestart)
            {
                _restartTimer += Time.deltaTime;
                if (_restartTimer >= _restartDelay)
                {
                    _animator.Play(_stateHash, 0, 0f);
                    _waitingRestart = false;
                    _warnShown = false;
                }
                return;
            }

            float clipLength = Mathf.Max(0.01f, _clipLength);
            float time = Mathf.Min(state.normalizedTime, 1f) * clipLength;

            // 起跳瞬间：显示预警圈，倒计时时长 = 滞空时长（落地 - 起跳）
            if (!_warnShown && time >= _takeoffTime)
            {
                _warnShown = true;
                float airTime = Mathf.Max(0.05f, _landTime - _takeoffTime);
                _view.ShowAt(transform.position + _landingOffset, airTime);
            }

            // 动画播完：进入重启等待（落地时 fill 已满，圈由 View 自动隐藏）
            if (state.normalizedTime >= 1f && _restartDelay > 0f)
            {
                _waitingRestart = true;
                _restartTimer = 0f;
                _warnShown = false;
            }
        }
    }
}