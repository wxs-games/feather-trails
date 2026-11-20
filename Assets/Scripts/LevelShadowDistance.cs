using UnityEngine;

// Keep nearby ground within the shadow range of the elevated gameplay camera.
public sealed class LevelShadowDistance : MonoBehaviour
{
    [SerializeField, Min(0f)] private float _minimumShadowDistance = 50f;

    private void Awake()
    {
        if (QualitySettings.shadows != ShadowQuality.Disable && QualitySettings.shadowDistance < _minimumShadowDistance)
            QualitySettings.shadowDistance = _minimumShadowDistance;
    }
}
