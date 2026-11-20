using UnityEngine;

namespace Weixin.ArtPreview
{
    // Isolated visual preview only. Combat AI, targeting and damage are separate gameplay work.
    public sealed class PigSequencePreview : MonoBehaviour
    {
        [SerializeField] private Animator _animator;
        [SerializeField] private GameObject _weapon;
        [SerializeField] private Transform _movingRoot;
        [SerializeField] private float _walkSpeed = .65f;
        [SerializeField] private Camera _previewCamera;
        [SerializeField] private SkinnedMeshRenderer _skin;
        [SerializeField] private Transform _hand;
        [SerializeField] private Transform _stowBone;
        [SerializeField] private float _previewHeight = 7f;
        [SerializeField] private float _previewAngle = 55f;
        [SerializeField] private float _cameraFollowRate = 5f;

        private static readonly int Ride = Animator.StringToHash("Ride_Grip_Hold");
        private static readonly int Walk = Animator.StringToHash("Walk_InPlace_Trial");
        private static readonly int Charge = Animator.StringToHash("Charge_Attack_Trial");
        private static readonly int Equip = Animator.StringToHash("Equip_RollingPin_Trial");
        private int _previousState;
        private Vector3 _cameraOffset;
        private bool _transferring;
        private Vector3 _transferStart;
        private Quaternion _transferRotation;

        private void Awake()
        {
            if (_animator == null || _weapon == null || _movingRoot == null || _hand == null || _stowBone == null)
            {
                enabled = false;
                return;
            }
            _cameraOffset = new Vector3(0f, _previewHeight, -_previewHeight / Mathf.Tan(_previewAngle * Mathf.Deg2Rad));
            _weapon.SetActive(true);
            StowWeapon();
        }

        private void Update()
        {
            var info = _animator.GetCurrentAnimatorStateInfo(0);
            var state = info.shortNameHash;
            if (state != _previousState)
            {
                if (state == Ride)
                {
                    _movingRoot.localPosition = Vector3.zero;
                    StowWeapon();
                }
                if (state == Walk || state == Charge) AttachWeaponToHand();
                _previousState = state;
            }
            if (state == Equip) UpdateWeaponTransfer(info.normalizedTime);
            if (state == Walk && _animator.speed > 0f)
                _movingRoot.position += _movingRoot.parent.right * (_walkSpeed * Time.deltaTime);
        }

        private void StowWeapon()
        {
            _transferring = false;
            var item = _weapon.transform;
            item.SetParent(_stowBone, false);
            item.localPosition = new Vector3(.0032011f, .0055704f, -.0033672f);
            item.localRotation = Quaternion.identity;
            item.localScale = Vector3.one * .01f;
        }

        private void AttachWeaponToHand()
        {
            if (_weapon.transform.parent == _hand && !_transferring) return;
            _transferring = false;
            var item = _weapon.transform;
            item.SetParent(_hand, false);
            item.localPosition = new Vector3(0f, .00075f, 0f);
            item.localRotation = Quaternion.Euler(0f, 0f, 80f);
            item.localScale = Vector3.one * .01f;
        }

        private void UpdateWeaponTransfer(float normalizedTime)
        {
            if (normalizedTime < .32f) return;
            var item = _weapon.transform;
            if (!_transferring && item.parent == _stowBone)
            {
                _transferring = true;
                item.SetParent(_hand, true);
                _transferStart = item.localPosition;
                _transferRotation = item.localRotation;
            }
            if (!_transferring) return;
            var t = Mathf.Clamp01((normalizedTime - .32f) / .12f);
            t = t * t * (3f - 2f * t);
            item.localPosition = Vector3.Lerp(_transferStart, new Vector3(0f, .00075f, 0f), t);
            item.localRotation = Quaternion.Slerp(_transferRotation, Quaternion.Euler(0f, 0f, 80f), t);
            if (normalizedTime >= .44f) AttachWeaponToHand();
        }

        private void LateUpdate()
        {
            if (_previewCamera == null || _skin == null) return;
            var state = _animator.GetCurrentAnimatorStateInfo(0).shortNameHash;
            var center = state == Equip || state == Walk || state == Charge ? _skin.bounds.center : Vector3.zero;
            var target = new Vector3(center.x, 0f, center.z) + _cameraOffset;
            _previewCamera.transform.position = Vector3.Lerp(_previewCamera.transform.position, target, Mathf.Clamp01(_cameraFollowRate * Time.deltaTime));
            _previewCamera.transform.rotation = Quaternion.Euler(_previewAngle, 0f, 0f);
        }
    }
}
