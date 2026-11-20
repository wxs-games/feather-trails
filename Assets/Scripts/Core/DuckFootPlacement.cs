using UnityEngine;

namespace CasualPrototype.Core
{
    /// <summary>Adapts the generic duck rig's stride and holds each sole during ground contact.</summary>
    [DefaultExecutionOrder(-10)]
    public sealed class DuckFootPlacement : MonoBehaviour
    {
        [Header("绑定")]
        [SerializeField] private MovementController _movement;
        [SerializeField] private Animator _animator;
        [SerializeField] private Transform _leftFoot;
        [SerializeField] private Transform _rightFoot;

        private static readonly int s_runState = Animator.StringToHash("Base Layer.Run");
        private Foot _left;
        private Foot _right;
        private float _previousRunTime;
        private float _influence;
        private bool _samplingRun;
        private Quaternion _footHeading;
        private int _teleportedFrame = -1;

        private void Awake()
        {
            if (_movement == null || _animator == null || _leftFoot == null || _rightFoot == null)
            {
                enabled = false;
                return;
            }

            // The markers are the average of the lowest vertices of each webbed foot at rest.
            _left = new Foot(transform, _leftFoot, new Vector3(-0.00014f, 0.35410f, 0.15679f), 0.95f);
            _right = new Foot(transform, _rightFoot, new Vector3(0.04537f, 0.35464f, 0.15631f), 0.45f);
        }

        private void OnEnable() => _movement.OnTeleported += HandleTeleport;

        private void OnDisable()
        {
            if (_movement != null) _movement.OnTeleported -= HandleTeleport;
            _left?.RestorePose();
            _right?.RestorePose();
            ClearContacts();
        }

        private void HandleTeleport()
        {
            _teleportedFrame = Time.frameCount;
            ClearContacts();
        }

        private void ClearContacts()
        {
            _influence = 0f;
            _samplingRun = false;
            _footHeading = transform.rotation;
            _left?.ClearContact();
            _right?.ClearContact();
        }

        private void Update()
        {
            // Restore the unmodified pose before Animator evaluates the next frame.
            if (Time.deltaTime <= 0f) return;
            _left.RestorePose();
            _right.RestorePose();
        }

        private void LateUpdate()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;

            AnimatorStateInfo state = _animator.GetCurrentAnimatorStateInfo(0);
            if (state.fullPathHash != s_runState || !_movement.isActiveAndEnabled ||
                _movement.IsInKnockback || _teleportedFrame == Time.frameCount)
            {
                ClearContacts();
                return;
            }

            float time = state.normalizedTime;
            float cyclesPerSecond = _samplingRun ? (time - _previousRunTime) / dt : 0f;
            if (!_samplingRun) _footHeading = transform.rotation;
            _previousRunTime = time;
            _samplingRun = true;
            float speed = _movement.CurrentMoveSpeed;
            float lowSpeedWeight = 1f - Mathf.InverseLerp(2.1f, 3.5f, speed);
            float targetInfluence = speed > 0.01f ? lowSpeedWeight : 0f;
            _influence = Mathf.MoveTowards(_influence, targetInfluence, dt / 0.075f);
            _footHeading = Quaternion.Slerp(_footHeading, transform.rotation, 1f - Mathf.Exp(-15f * dt));
            float turnAngle = Quaternion.Angle(_footHeading, transform.rotation);
            if (_influence <= 0f && turnAngle < 0.5f)
            {
                _left.ClearContact();
                _right.ClearContact();
                return;
            }
            if (cyclesPerSecond <= 0f) return;

            // The sole travels back at about 2 world units per second at one cycle per second.
            // Shorten low-speed steps before correcting the planted part of the cycle.
            float stride = Mathf.Lerp(1f, Mathf.Clamp(speed / (2f * cyclesPerSecond), 0.18f, 1f), _influence);
            Quaternion heading = Quaternion.Slerp(transform.rotation, _footHeading, Mathf.Lerp(0.55f, 1f, _influence));
            Quaternion turn = heading * Quaternion.Inverse(transform.rotation);
            float pivotLift = 0.12f * Mathf.InverseLerp(15f, 60f, turnAngle);
            _left.Apply(_movement, transform, time, stride, _influence, turn, pivotLift);
            _right.Apply(_movement, transform, time, stride, _influence, turn, pivotLift);
        }

        private sealed class Foot
        {
            private readonly Transform _bone;
            private readonly Transform _leg;
            private readonly Vector3 _localSole;
            private readonly Vector3 _restSole;
            private readonly Quaternion _restRotation;
            private readonly float _touchdown;
            private Vector3 _anchor;
            private Quaternion _anchorRotation;
            private int _anchorCycle = int.MinValue;
            private bool _anchored;
            private Vector3 _animatedLocalPosition;
            private Quaternion _animatedLocalRotation;
            private Quaternion _animatedLegRotation;
            private Vector3 _animatedLegPosition;
            private bool _poseChanged;

            public Foot(Transform root, Transform bone, Vector3 localSole, float touchdown)
            {
                _bone = bone;
                _leg = bone.parent;
                _localSole = localSole;
                _restSole = root.InverseTransformPoint(bone.TransformPoint(localSole));
                _restRotation = Quaternion.Inverse(root.rotation) * bone.rotation;
                _touchdown = touchdown;
            }

            public void ClearContact() => _anchorCycle = int.MinValue;

            public void RestorePose()
            {
                if (!_poseChanged) return;
                _leg.localPosition = _animatedLegPosition;
                _leg.localRotation = _animatedLegRotation;
                _bone.localPosition = _animatedLocalPosition;
                _bone.localRotation = _animatedLocalRotation;
                _poseChanged = false;
            }

            public void Apply(MovementController movement, Transform root, float time, float stride, float influence, Quaternion turn, float pivotLift)
            {
                Vector3 animatedSole = _bone.TransformPoint(_localSole);
                Vector3 rest = root.TransformPoint(_restSole);
                Vector3 offset = animatedSole - rest;
                float lift = Mathf.Lerp(0.32f, 1f, stride);
                Vector3 sole = rest + Vector3.Scale(offset, new Vector3(stride, lift, stride));
                sole = root.position + turn * (sole - root.position);
                Vector3 legPosition = root.position + turn * (_leg.position - root.position);
                Quaternion neutral = root.rotation * _restRotation;
                Quaternion flat = turn * neutral;
                Quaternion rotation = turn * Quaternion.Slerp(neutral, _bone.rotation, lift);

                float contactTime = time - _touchdown;
                int cycle = Mathf.FloorToInt(contactTime);
                float phase = (contactTime - cycle) / 0.22f;
                float contact = 0f;
                if (phase < 1f && influence > 0f)
                {
                    if (cycle != _anchorCycle)
                    {
                        _anchorCycle = cycle;
                        _anchored = movement.TryGetGroundPosition(sole, out _anchor);
                        _anchor.y += 0.024f;
                        _anchorRotation = flat;
                    }
                    if (_anchored)
                    {
                        Vector3 pull = _anchor - sole;
                        // Release smoothly if a sudden turn takes the leg beyond its reach.
                        float reach = Mathf.SmoothStep(1f, 0f, Mathf.InverseLerp(0.22f, 0.36f, pull.magnitude));
                        contact = Mathf.SmoothStep(0f, 1f, phase / 0.25f) *
                            Mathf.SmoothStep(1f, 0f, (phase - 0.68f) / 0.32f) * reach * influence;
                        sole += Vector3.ClampMagnitude(pull, 0.24f) * contact;
                        rotation = Quaternion.Slerp(rotation, Quaternion.RotateTowards(rotation, _anchorRotation, 40f), contact);
                    }
                }

                // Once the pivot foot releases, lift it into the turn instead of dragging it.
                sole.y += pivotLift * (1f - contact);
                Vector3 ankle = sole - rotation * Vector3.Scale(_localSole, _bone.lossyScale);
                Vector3 animatedLeg = _bone.position - _leg.position;
                Vector3 correctedLeg = ankle - legPosition;
                float length = animatedLeg.magnitude;
                if (length < 0.01f || correctedLeg.sqrMagnitude < 0.0001f) return;
                correctedLeg = correctedLeg.normalized * Mathf.Clamp(correctedLeg.magnitude, length * 0.84f, length * 1.14f);

                _animatedLegRotation = _leg.localRotation;
                _animatedLegPosition = _leg.localPosition;
                _animatedLocalPosition = _bone.localPosition;
                _animatedLocalRotation = _bone.localRotation;
                _poseChanged = true;
                Quaternion legRotation = Quaternion.FromToRotation(turn * animatedLeg, correctedLeg) * turn * _leg.rotation;
                _leg.SetPositionAndRotation(legPosition, legRotation);
                _bone.SetPositionAndRotation(legPosition + correctedLeg, rotation);
            }
        }
    }
}
