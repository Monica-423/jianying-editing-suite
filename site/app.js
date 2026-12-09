(() => {
  "use strict";

  const REPO_URL = "https://github.com/Monica-423/jianying-editing-suite";

  const PROMPTS = {
    install: {
      text: `请从 ${REPO_URL} 获取剪映剪辑技能套件，按 INSTALL_PROMPT.md 部署并挂载到当前 Agent。用合成素材验收，导入测试草稿并在剪映专业版首页确认可见、可打开、可播放。汇报各项结果和待配置项。`,
      hint: "粘贴到你的 AI 助手自动完成部署与首页草稿验收；首次全程冷启动安装约需 20M 累计 token，请选择合适模型或预留充足额度。",
    },
    edit: {
      text: "使用 jianying-editing-suite 处理 <你的素材文件夹>，目标时长 <如 60 秒>，帮我挑出好镜头、配旁白与字幕、配原创避让音乐，输出编号素材包与可编辑剪映草稿并放到剪映首页。",
      hint: "把尖括号换成你的素材文件夹和时长，就可以去忙别的事。",
    },
    import: {
      text: "使用 jianying-draft-import 把收到的 <Jianying-draft.zip> 恢复并导入到我的剪映专业版首页，草稿命名为 <新草稿名称>。",
      hint: "导入前先保存并退出剪映，完成后直接打开首页继续精调。",
    },
  };

  const SKILLS = [
    {
      name: "jianying-editing-suite",
      title: "全链路初剪总控",
      desc: "给一个素材文件夹和想法，一路做到编号素材包与剪映首页可编辑草稿。",
    },
    {
      name: "jianying-media-prepare",
      title: "素材整理与解码检查",
      desc: "建立独立工作副本，提前发现坏片并抽取关键画面，保护你的原始素材。",
    },
    {
      name: "jianying-media-analysis",
      title: "看片与听声理解",
      desc: "按原片时间理清每段画面动作和原声内容，为挑镜头提供清楚依据。",
    },
    {
      name: "jianying-voice-captions",
      title: "旁白配音与逐字字幕",
      desc: "用已有录音或生成新旁白，自动断成易读单行字幕并与人声精准对齐。",
    },
    {
      name: "jianying-music",
      title: "原创配乐与人声避让",
      desc: "生成原创器乐或混入授权音乐，说话时轻铺底色、停顿时平缓抬升。",
    },
    {
      name: "jianying-visual-assets",
      title: "封面与讲解图页核验",
      desc: "统一管理视频里用到的封面、插图和截图，核对画面清晰度与出现位置。",
    },
    {
      name: "jianying-draft-build",
      title: "剪映草稿装配与登记",
      desc: "把镜头、音频、字幕和配乐排成四轨草稿，回传原目录并放进剪映首页。",
    },
    {
      name: "jianying-draft-transfer",
      title: "已有草稿打包与迁移",
      desc: "在不改动原稿的前提下，把本地草稿连同素材一起打成便携交接包。",
    },
    {
      name: "jianying-draft-import",
      title: "交接包一键还原首页",
      desc: "收到同事或另一台电脑发来的交接包，重连本地素材后直接装进剪映首页。",
    },
  ];

  async function copyText(value) {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(value);
      return;
    }
    const area = document.createElement("textarea");
    area.value = value;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    document.execCommand("copy");
    document.body.removeChild(area);
  }

  function flashButton(button, copiedLabel, defaultLabel, liveEl) {
    const target = button.querySelector(".btn-label") || button;
    target.textContent = copiedLabel;
    if (liveEl) liveEl.textContent = copiedLabel;
    clearTimeout(button._resetTimer);
    button._resetTimer = setTimeout(() => {
      target.textContent = defaultLabel;
    }, 2000);
  }

  function initPromptCard() {
    let activeKey = "install";
    const tabs = Array.from(document.querySelectorAll(".prompt-tab[data-scenario]"));
    const quoteEl = document.getElementById("prompt-text");
    const hintEl = document.getElementById("prompt-hint");
    const copyBtn = document.getElementById("copy-prompt-btn");
    const bottomCopyBtn = document.getElementById("copy-install-bottom");
    const liveEl = document.getElementById("copy-live");

    function render() {
      const current = PROMPTS[activeKey];
      quoteEl.textContent = current.text;
      hintEl.textContent = current.hint;
      tabs.forEach((tab) => {
        const selected = tab.dataset.scenario === activeKey;
        tab.classList.toggle("is-active", selected);
        tab.setAttribute("aria-selected", String(selected));
      });
    }

    tabs.forEach((tab, index) => {
      tab.addEventListener("click", () => {
        activeKey = tab.dataset.scenario;
        render();
      });
      tab.addEventListener("keydown", (event) => {
        if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
          event.preventDefault();
          const dir = event.key === "ArrowRight" ? 1 : -1;
          const next = tabs[(index + dir + tabs.length) % tabs.length];
          activeKey = next.dataset.scenario;
          render();
          next.focus();
        }
      });
    });

    copyBtn.addEventListener("click", async () => {
      await copyText(quoteEl.textContent);
      flashButton(copyBtn, "已复制，直接粘贴给 AI", "复制给 AI", liveEl);
    });

    if (bottomCopyBtn) {
      bottomCopyBtn.addEventListener("click", async () => {
        await copyText(PROMPTS.install.text);
        flashButton(bottomCopyBtn, "已复制安装话术", "复制首次安装话术", liveEl);
      });
    }

    render();
  }

  function initTrackAccordion() {
    const items = Array.from(document.querySelectorAll(".track-item"));
    items.forEach((item) => {
      const trigger = item.querySelector(".track-trigger");
      const detail = item.querySelector(".track-detail");
      const toggle = item.querySelector(".track-toggle");
      trigger.addEventListener("click", () => {
        const willOpen = !item.classList.contains("is-open");
        items.forEach((other) => {
          const isTarget = other === item && willOpen;
          other.classList.toggle("is-open", isTarget);
          other.querySelector(".track-trigger").setAttribute("aria-expanded", String(isTarget));
          other.querySelector(".track-detail").hidden = !isTarget;
          other.querySelector(".track-toggle").textContent = isTarget ? "−" : "+";
        });
      });
      // Sync initial attributes
      const isOpen = item.classList.contains("is-open");
      trigger.setAttribute("aria-expanded", String(isOpen));
      detail.hidden = !isOpen;
      toggle.textContent = isOpen ? "−" : "+";
    });
  }

  function initSkillsList() {
    const container = document.getElementById("skills-list");
    if (!container) return;
    container.innerHTML = SKILLS.map(
      (skill) => `
      <article class="skill-row">
        <div class="skill-row-top">
          <h4>${skill.title}</h4>
          <a href="${REPO_URL}/blob/main/skills/${skill.name}/SKILL.md" target="_blank" rel="noopener">查看说明</a>
        </div>
        <p>${skill.desc}</p>
      </article>`
    ).join("");
  }

  document.addEventListener("DOMContentLoaded", () => {
    initPromptCard();
    initTrackAccordion();
    initSkillsList();
  });
})();
