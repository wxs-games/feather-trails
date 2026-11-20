using UnityEngine;

namespace CasualPrototype.Core
{
    /// <summary>Emits small ground-level puffs at two configured points in the run cycle.</summary>
    public sealed class RunFootstepDust : MonoBehaviour
    {
        [Header("References")]
        [SerializeField] private MovementController _movement;
        [SerializeField] private Animator _animator;
        [SerializeField] private ParticleSystem _dust;
        [SerializeField] private Transform _leftFoot;
        [SerializeField] private Transform _rightFoot;

        [Header("Footsteps")]
        [Range(0f, 1f)] [SerializeField] private float _leftStepPhase = 0.25f;
        [Range(0f, 1f)] [SerializeField] private float _rightStepPhase = 0.75f;
        [Min(1)] [SerializeField] private int _particlesPerStep = 4;
        [SerializeField] private float _groundOffset = 0.03f;

        private static readonly int RunState = Animator.StringToHash("Base Layer.Run");
        private float _previousTime;
        private bool _tracking;

        private void LateUpdate()
        {
            if (_movement == null || _animator == null || _dust == null ||
                _leftFoot == null || _rightFoot == null || !_movement.IsMoving)
            {
                _tracking = false;
                return;
            }

            var state = _animator.GetCurrentAnimatorStateInfo(0);
            if (state.fullPathHash != RunState)
            {
                _tracking = false;
                return;
            }

            var time = state.normalizedTime;
            if (_tracking && time >= _previousTime)
            {
                if (CrossedPhase(_previousTime, time, _leftStepPhase)) EmitAt(_leftFoot);
                if (CrossedPhase(_previousTime, time, _rightStepPhase)) EmitAt(_rightFoot);
            }

            _previousTime = time;
            _tracking = true;
        }

        private static bool CrossedPhase(float previous, float current, float phase)
        {
            return Mathf.FloorToInt(previous - phase) < Mathf.FloorToInt(current - phase);
        }

        private void EmitAt(Transform foot)
        {
            var position = foot.position;
            position.y = transform.position.y + _groundOffset;
            _dust.transform.position = position;
            _dust.Emit(_particlesPerStep);
        }
    }
}
