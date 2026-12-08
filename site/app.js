(() => {
  "use strict";

  const REPO_URL = "https://github.com/Monica-423/jianying-editing-suite";

  const CLIENTS = {
    all: {
      label: "通用全端",
      mount: "~/.agents/skills/ + 已安装宿主目录",
      flag: "",
      skillPrefix: "",
    },
    antigravity: {
      label: "Antigravity",
      mount: "~/.gemini/config/skills/ 与 ~/.agents/skills/",
      flag: " --client agents --client antigravity",
      skillPrefix: "/",
    },
    codex: {
      label: "Codex",
      mount: "~/.codex/skills/ 与 ~/.agents/skills/",
      flag: " --client agents --client codex",
      skillPrefix: "$",
    },
    claude: {
      label: "Claude Code",
      mount: "~/.claude/skills/ 与 ~/.agents/skills/",
      flag: " --client agents --client claude",
      skillPrefix: "/",
    },
    cursor: {
      label: "Cursor",
      mount: "~/.cursor/skills/ 与 ~/.agents/skills/",
      flag: " --client agents --client cursor",
      skillPrefix: "",
    },
    workbuddy: {
      label: "WorkBuddy",
      mount: "~/.workbuddy/skills/ 与 ~/.agents/skills/",
      flag: " --client agents --client workbuddy",
      skillPrefix: "$",
    },
  };

  function skillRef(clientKey, skillName) {
    const prefix = CLIENTS[clientKey].skillPrefix;
    return prefix ? `${prefix}${skillName}` : skillName;
  }

  const SCENARIOS = {
    install: (clientKey) => {
      const client = CLIENTS[clientKey];
      const targetNote =
        clientKey === "all"
          ? "并挂载到当前 Agent 的技能目录"
          : `并定向挂载到 ${client.label} 技能目录（activate${client.flag}）`;
      return {
        text: `请从 ${REPO_URL} 获取剪映剪辑技能套件，按仓库的 INSTALL_PROMPT.md 在 $HOME\\jianying-editing-suite 完成部署、运行时检查与合成验收，${targetNote}，完成后汇报可用能力和待配置项。`,
        meta: `挂载路径：${client.mount}`,
      };
    },
    "full-edit": (clientKey) => ({
      text: `使用 ${skillRef(clientKey, "jianying-editing-suite")} 处理 <素材文件夹>，目标时长 <时长>，按原片画面动作和原声输出编号素材包与可编辑剪映草稿并登记到首页。`,
      meta: `调用技能：jianying-editing-suite · 成品回传至 <素材文件夹>/剪映交付/<任务名>/`,
    }),
    "import-zip": (clientKey) => ({
      text: `使用 ${skillRef(clientKey, "jianying-draft-import")} 将 <Jianying-draft.zip> 校验清单与素材哈希、重连本机路径并登记到剪映首页，命名为 <草稿名>。`,
      meta: `调用技能：jianying-draft-import · 导入前先保存并退出剪映专业版`,
    }),
    "audio-pack": (clientKey) => ({
      text: `先用 ${skillRef(clientKey, "jianying-voice-captions")} 生成或对齐旁白 WAV 与 SRT 字幕，再用 ${skillRef(clientKey, "jianying-music")} 渲染原创避让配乐并输出 dialogue.wav、bgm.wav 与响度回执。`,
      meta: `组合技能：jianying-voice-captions + jianying-music`,
    }),
  };

  const INSPECTOR_ITEMS = {
    audio: {
      title: "001-音频 / A1 旁白音轨",
      detail: "包含 48 kHz 旁白总轨或分轨 WAV 与配乐分轨，全部通过采样率与响度核验并写入交接清单。",
      tip: "在剪映时间线中可单独调整旁白音量与起止点，配合分轨 BGM 做局部压低或微移。",
      tree: "audio",
      track: "audio",
    },
    video: {
      title: "002-视频 / V1 视频主轨",
      detail: "按数字前缀编号排序的实拍镜头与动画视频，草稿内路径自动重连为本机可读取文件并通过原生桥接读回校验。",
      tip: "打开草稿后可直接微调入出点、转场或替换单镜头，其余音轨与字幕保持原有对齐。",
      tree: "video",
      track: "video",
    },
    image: {
      title: "003-图像 / 静图与封面素材",
      detail: "存放审核通过的讲解图页、证据截图与视频封面，关联 visual-assets.json 哈希清单确保来源与画面一致。",
      tip: "可在剪映媒体区按编号顺次替换高分辨率封面或静态插页，工程结构保持清晰。",
      tree: "image",
      track: "video",
    },
    subtitle: {
      title: "004-字幕 / T1 词级对齐字幕轨",
      detail: "由对齐时间戳生成的单行断句 SRT 与时间线文本片段，与旁白句段一一对应并随工程自动装配。",
      tip: "支持在剪映中直接修改文案、字体和样式；如需保留跨设备再封装能力，可参考 VERIFICATION.md。",
      tree: "subtitle",
      track: "subtitle",
    },
    bgm: {
      title: "A2 原创乐谱配乐（旁白避让）",
      detail: "根据旁白区间自动生成音乐避让包络：说话时轻铺底色，停顿空隙平缓抬升，输出 dialogue.wav、bgm.wav 与 mix.wav。",
      tip: "可单独调整谱面文件重渲染 BGM，或在剪映中直接微调 A2 轨关键帧音量。",
      tree: "audio",
      track: "bgm",
    },
    draft: {
      title: "剪映草稿 / 首页已登记工程",
      detail: "包含重连本地素材后的 draft_content.json、draft_meta_info.json 与草稿封面；剪映退出时自动原子写入 root_meta_info.json。",
      tip: "重新打开剪映即可在首页直接进入编辑、实时播放与 1080p 导出，并通过 record-ui 记录实测状态。",
      tree: "draft",
      track: "video",
    },
    zip: {
      title: "Jianying-draft.zip（跨设备交接包）",
      detail: "在 build 时追加 --handoff-zip 按需生成，内置 manifest.json 与全部媒体文件的 SHA-256 哈希清单。",
      tip: "接收端直接运行 import-draft 校验解压并登记到本机剪映首页，原素材路径脱离后仍可完整恢复。",
      tree: "zip",
      track: "video",
    },
  };

  const SKILLS = [
    {
      name: "jianying-editing-suite",
      title: "全链路剪辑统筹",
      category: "pipeline",
      categoryLabel: "从零成片",
      desc: "串联素材准备、画面与语音理解、配音字幕、配乐混音、编号素材包和剪映首页草稿登记的整片总控。",
      io: "素材目录 → 编号素材包 + 首页草稿",
    },
    {
      name: "jianying-media-prepare",
      title: "素材准备与哈希核验",
      category: "pipeline",
      categoryLabel: "从零成片",
      desc: "复制源视频至独立任务目录，执行完整解码检查、SHA-256 哈希记录及关键帧时码提取。",
      io: "原始视频 → sources.json + 采样帧",
    },
    {
      name: "jianying-media-analysis",
      title: "视频时序与原声理解",
      category: "pipeline",
      categoryLabel: "从零成片",
      desc: "通过 Agent Plan 按 30 秒原片时间窗理解画面动作与镜头运动（支持时序帧自动回退）并转写原声。",
      io: "sources.json → analysis.json 剪辑证据",
    },
    {
      name: "jianying-draft-build",
      title: "草稿构建与首页登记",
      category: "pipeline",
      categoryLabel: "从零成片",
      desc: "按剪辑计划装配四轨剪映草稿与编号素材包，回传原始输入目录，支持按需追加 --handoff-zip。",
      io: "production-plan.json → 剪映交付目录",
    },
    {
      name: "jianying-voice-captions",
      title: "配音合成与字幕对齐",
      category: "audio",
      categoryLabel: "音频与字幕",
      desc: "支持已有录音组装（assemble）、云端旁白合成（synthesize）、云识别（asr）与词级时间戳对齐（align）。",
      io: "段落清单 → 48 kHz WAV + SRT",
    },
    {
      name: "jianying-music",
      title: "原创配乐与旁白避让",
      category: "audio",
      categoryLabel: "音频与字幕",
      desc: "依据原创音符谱面或授权音频渲染 BGM，结合字幕提示区间自动执行旁白避让混音并输出响度回执。",
      io: "旁白 + 谱面/音频 → 分轨 WAV + 回执",
    },
    {
      name: "jianying-visual-assets",
      title: "视觉素材与图页审核",
      category: "visual",
      categoryLabel: "视觉审核",
      desc: "维护讲解图页、封面与证据截图的来源清单，校验原图 SHA-256 哈希、画面覆盖与计划引用位置。",
      io: "visual-assets.json → audit-images 核验",
    },
    {
      name: "jianying-draft-transfer",
      title: "已有草稿封装与恢复",
      category: "transfer",
      categoryLabel: "迁移与导入",
      desc: "只读保全源草稿，将本地工程及关联媒体封装为带哈希清单的便携 ZIP，并在独立目录异路径恢复校验。",
      io: "本地草稿 ↔ 便携 ZIP / 隔离恢复",
    },
    {
      name: "jianying-draft-import",
      title: "交接 ZIP 一键导入首页",
      category: "transfer",
      categoryLabel: "迁移与导入",
      desc: "校验交接包清单与素材 SHA-256，重写本机路径并通过原生桥接读回，原子写入剪映首页草稿索引。",
      io: "Jianying-draft.zip → 剪映首页草稿",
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
    }, 1800);
  }

  function initPromptLauncher() {
    let activeScenario = "install";
    let activeClient = "all";

    const scenarioBtns = Array.from(document.querySelectorAll("[data-scenario]"));
    const clientBtns = Array.from(document.querySelectorAll("[data-client]"));
    const promptEl = document.getElementById("prompt-text");
    const metaEl = document.getElementById("prompt-meta");
    const copyPromptBtn = document.getElementById("copy-prompt-btn");
    const copyCmdBtn = document.getElementById("copy-cmd-btn");
    const deployCmdCode = document.getElementById("deploy-cmd-code");
    const liveEl = document.getElementById("copy-live");

    function render() {
      const result = SCENARIOS[activeScenario](activeClient);
      promptEl.textContent = result.text;
      metaEl.textContent = result.meta;

      scenarioBtns.forEach((btn) => {
        const selected = btn.dataset.scenario === activeScenario;
        btn.classList.toggle("is-active", selected);
        btn.setAttribute("aria-selected", String(selected));
      });

      clientBtns.forEach((btn) => {
        const selected = btn.dataset.client === activeClient;
        btn.classList.toggle("is-active", selected);
        btn.setAttribute("aria-pressed", String(selected));
      });

      const flag = CLIENTS[activeClient].flag;
      deployCmdCode.textContent =
        `$deploy = Join-Path $HOME 'jianying-editing-suite'\n` +
        `$stage = python -B .\\scripts\\deploy.py --workspace $deploy stage --ref main | ConvertFrom-Json\n` +
        `& (Join-Path $stage.source 'scripts/setup.ps1') -Workspace $deploy\n` +
        `python -B .\\scripts\\deploy.py --workspace $deploy activate $stage.commit${flag}`;
    }

    scenarioBtns.forEach((btn, index) => {
      btn.addEventListener("click", () => {
        activeScenario = btn.dataset.scenario;
        render();
      });
      btn.addEventListener("keydown", (event) => {
        if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
          event.preventDefault();
          const dir = event.key === "ArrowRight" ? 1 : -1;
          const next = scenarioBtns[(index + dir + scenarioBtns.length) % scenarioBtns.length];
          activeScenario = next.dataset.scenario;
          render();
          next.focus();
        }
      });
    });

    clientBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeClient = btn.dataset.client;
        render();
      });
    });

    copyPromptBtn.addEventListener("click", async () => {
      await copyText(promptEl.textContent);
      flashButton(copyPromptBtn, "已复制提示词", "复制提示词", liveEl);
    });

    copyCmdBtn.addEventListener("click", async () => {
      await copyText(deployCmdCode.textContent);
      flashButton(copyCmdBtn, "已复制", "复制命令", liveEl);
    });

    render();
  }

  function initWorkbench() {
    const stageBtns = Array.from(document.querySelectorAll("[data-stage]"));
    const stagePanels = Array.from(document.querySelectorAll("[data-stage-panel]"));

    function setStage(stageKey) {
      stageBtns.forEach((btn) => {
        const active = btn.dataset.stage === stageKey;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-selected", String(active));
      });
      stagePanels.forEach((panel) => {
        const active = panel.dataset.stagePanel === stageKey;
        panel.hidden = !active;
        panel.classList.toggle("is-active", active);
      });
    }

    stageBtns.forEach((btn, index) => {
      btn.addEventListener("click", () => setStage(btn.dataset.stage));
      btn.addEventListener("keydown", (event) => {
        if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
          event.preventDefault();
          const dir = event.key === "ArrowRight" ? 1 : -1;
          const next = stageBtns[(index + dir + stageBtns.length) % stageBtns.length];
          setStage(next.dataset.stage);
          next.focus();
        }
      });
    });

    const treeItems = Array.from(document.querySelectorAll(".tree-item[data-inspect]"));
    const trackRows = Array.from(document.querySelectorAll(".track-row[data-inspect]"));
    const titleEl = document.getElementById("inspect-title");
    const detailEl = document.getElementById("inspect-detail");
    const tipEl = document.getElementById("inspect-tip");

    function selectInspect(key) {
      const info = INSPECTOR_ITEMS[key];
      if (!info) return;
      titleEl.textContent = info.title;
      detailEl.textContent = info.detail;
      tipEl.textContent = info.tip;

      treeItems.forEach((item) => {
        const match = item.dataset.inspect === info.tree;
        item.classList.toggle("is-selected", match);
        item.setAttribute("aria-selected", String(match));
      });

      trackRows.forEach((row) => {
        row.classList.toggle("is-selected", row.dataset.inspect === info.track);
      });
    }

    treeItems.forEach((item) => {
      item.addEventListener("click", () => selectInspect(item.dataset.inspect));
    });
    trackRows.forEach((row) => {
      row.addEventListener("click", () => selectInspect(row.dataset.inspect));
    });
  }

  function initSkillsRouter() {
    const grid = document.getElementById("skills-grid");
    const filterBtns = Array.from(document.querySelectorAll("[data-filter]"));
    let activeFilter = "all";

    function renderSkills() {
      const list = activeFilter === "all" ? SKILLS : SKILLS.filter((item) => item.category === activeFilter);
      grid.innerHTML = list
        .map(
          (skill) => `
          <article class="skill-card">
            <div class="skill-card-head">
              <span class="skill-id">${skill.name}</span>
              <span class="skill-cat">${skill.categoryLabel}</span>
            </div>
            <h3>${skill.title}</h3>
            <p>${skill.desc}</p>
            <div class="skill-io">
              <span>${skill.io}</span>
              <a href="${REPO_URL}/blob/main/skills/${skill.name}/SKILL.md" target="_blank" rel="noopener">SKILL.md →</a>
            </div>
          </article>`
        )
        .join("");

      filterBtns.forEach((btn) => {
        const active = btn.dataset.filter === activeFilter;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-pressed", String(active));
      });
    }

    filterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeFilter = btn.dataset.filter;
        renderSkills();
      });
    });

    renderSkills();
  }

  function initChecksumCopy() {
    const copyBtn = document.getElementById("copy-sha-btn");
    const shaEl = document.getElementById("sha-value");
    const liveEl = document.getElementById("copy-live");
    if (!copyBtn || !shaEl) return;
    copyBtn.addEventListener("click", async () => {
      await copyText(shaEl.textContent.trim());
      flashButton(copyBtn, "已复制", "复制摘要", liveEl);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initPromptLauncher();
    initWorkbench();
    initSkillsRouter();
    initChecksumCopy();
  });
})();
