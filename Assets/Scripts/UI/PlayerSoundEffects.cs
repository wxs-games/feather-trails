using CasualPrototype.Combat;
using CasualPrototype.Core;
using UnityEngine;

namespace CasualPrototype.UI
{
    [RequireComponent(typeof(PlayerHealth), typeof(MovementController), typeof(AudioSource))]
    public sealed class PlayerSoundEffects : MonoBehaviour
    {
        [SerializeField] private AudioClip _hurt;
        [SerializeField] private AudioClip _teleport;
        [SerializeField, Range(0f, 1f)] private float _volume = 0.6f;
        private PlayerHealth _health;
        private MovementController _movement;
        private AudioSource _source;

        private void Awake()
        {
            _health = GetComponent<PlayerHealth>();
            _movement = GetComponent<MovementController>();
            _source = GetComponent<AudioSource>();
            _source.playOnAwake = false;
            _source.spatialBlend = 0f;
        }

        private void OnEnable()
        {
            _health.OnDamaged += PlayHurt;
            _movement.OnTeleported += PlayTeleport;
        }

        private void OnDisable()
        {
            _health.OnDamaged -= PlayHurt;
            _movement.OnTeleported -= PlayTeleport;
        }

        private void PlayHurt(int damage, GameObject instigator) { if (_hurt != null) _source.PlayOneShot(_hurt, _volume); }
        private void PlayTeleport()
        {
            if (_teleport != null) _source.PlayOneShot(_teleport, _volume);
            var color = new Color(0.49f, 0.95f, 1f, 0.85f);
            ShockwaveRing.Spawn(_movement.TeleportOrigin, 0.72f, color, 0.22f, 0.13f);
            ShockwaveRing.Spawn(transform.position, 1.05f, color, 0.29f, 0.13f);
        }
    }
}
