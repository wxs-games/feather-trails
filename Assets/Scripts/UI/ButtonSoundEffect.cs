using UnityEngine;
using UnityEngine.UI;

namespace CasualPrototype.UI
{
    [RequireComponent(typeof(Button))]
    public sealed class ButtonSoundEffect : MonoBehaviour
    {
        [SerializeField] private AudioClip _click;
        [SerializeField] private AudioSource _source;
        [SerializeField, Range(0f, 1f)] private float _volume = 0.35f;
        private Button _button;

        private void Awake()
        {
            _button = GetComponent<Button>();
        }
        private void OnEnable() => _button.onClick.AddListener(PlayClick);
        private void OnDisable() => _button.onClick.RemoveListener(PlayClick);
        private void PlayClick() { if (_click != null && _source != null) _source.PlayOneShot(_click, _volume); }
    }
}
