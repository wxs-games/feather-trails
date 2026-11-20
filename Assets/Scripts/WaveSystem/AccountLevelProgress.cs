using UnityEngine;

namespace CasualPrototype.WaveSystem
{
    /// <summary>本机账号的关卡进度；未登录时保留编辑器直接测试的旧行为。</summary>
    public static class AccountLevelProgress
    {
        private const string LegacyKey = "survival_unlocked_level";
        private const string AccountKeyPrefix = "survival_unlocked_level_account_";
        private const string LegacyClaimedKey = "survival_legacy_progress_claimed";
        public static string CurrentAccountHash { get; private set; }
        private static string CurrentKey => CurrentAccountHash == null ? null : AccountKeyPrefix + CurrentAccountHash;

        public static void SetAccount(string accountHash)
        {
            CurrentAccountHash = accountHash;
        }

        public static void ClearAccount()
        {
            CurrentAccountHash = null;
        }

        public static void InitializeNewAccount(string accountHash)
        {
            PlayerPrefs.SetInt(AccountKeyPrefix + accountHash, 1);
            PlayerPrefs.Save();
        }

        public static bool RequiresLegacyChoice()
        {
            string key = CurrentKey;
            return key != null && !PlayerPrefs.HasKey(key)
                && PlayerPrefs.GetInt(LegacyClaimedKey, 0) == 0
                && PlayerPrefs.GetInt(LegacyKey, 1) > 1;
        }

        public static void ResolveLegacyChoice(bool claim)
        {
            string key = CurrentKey;
            if (key == null || PlayerPrefs.HasKey(key)) return;
            bool canClaim = claim && PlayerPrefs.GetInt(LegacyClaimedKey, 0) == 0;
            PlayerPrefs.SetInt(key, canClaim ? PlayerPrefs.GetInt(LegacyKey, 1) : 1);
            if (canClaim) PlayerPrefs.SetInt(LegacyClaimedKey, 1);
            PlayerPrefs.Save();
        }

        public static int GetUnlockedLevel()
        {
            return PlayerPrefs.GetInt(CurrentKey ?? LegacyKey, 1);
        }

        public static void SetUnlockedLevel(int level)
        {
            PlayerPrefs.SetInt(CurrentKey ?? LegacyKey, level);
            PlayerPrefs.Save();
        }
    }
}
