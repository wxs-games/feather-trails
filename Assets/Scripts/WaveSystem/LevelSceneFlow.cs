using UnityEngine.SceneManagement;

namespace CasualPrototype.WaveSystem
{
    /// <summary>一次场景切换的开局状态，不写入持久化进度。</summary>
    public static class LevelSceneFlow
    {
        private static bool _autoStart;
        private static int _carriedHp = -1;

        public static void LoadLevel(string sceneName, int carriedHp = -1)
        {
            _autoStart = true;
            _carriedHp = carriedHp;
            SceneManager.LoadScene(sceneName);
        }

        public static bool ConsumeAutoStart()
        {
            bool result = _autoStart;
            _autoStart = false;
            return result;
        }

        public static int ConsumeCarriedHp()
        {
            int result = _carriedHp;
            _carriedHp = -1;
            return result;
        }
    }
}
