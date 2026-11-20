using UnityEngine;

namespace CasualPrototype.EnemyAI
{
    [RequireComponent(typeof(EnemyAIController), typeof(AudioSource))]
    public sealed class EnemySoundEffects : MonoBehaviour
    {
        [SerializeField] private AudioClip _warning;
        [SerializeField] private AudioClip _landing;
        [SerializeField] private AudioClip _contact;
        [SerializeField, Range(0f, 1f)] private float _volume = 0.65f;
        private EnemyAIController _ai;
        private AudioSource _source;

        private void Awake()
        {
            _ai = GetComponent<EnemyAIController>();
            _source = GetComponent<AudioSource>();
            _source.playOnAwake = false;
            _source.spatialBlend = 0f;
        }

        private void OnEnable()
        {
            _ai.OnJumpWarning += PlayWarning;
            _ai.OnJumpLanded += PlayLanding;
            _ai.OnContactHit += PlayContact;
        }

        private void OnDisable()
        {
            _ai.OnJumpWarning -= PlayWarning;
            _ai.OnJumpLanded -= PlayLanding;
            _ai.OnContactHit -= PlayContact;
        }

        private void PlayWarning() { if (_warning != null) _source.PlayOneShot(_warning, _volume); }
        private void PlayLanding() { if (_landing != null) _source.PlayOneShot(_landing, _volume); }
        private void PlayContact() { if (_contact != null) _source.PlayOneShot(_contact, _volume); }
    }
}
