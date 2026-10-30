module.exports = async function (tp) {
  if (window.__CNS_RUNNING__) {
    console.warn("[CNS] Já está rodando. Abortando nova execução.");
    return;
  }
  window.__CNS_RUNNING__ = true;

  try {
    const vault = app.vault;
    const fm = app.fileManager;
    const m = window.moment;

    const BASE_ROOT = "Central/Pessoal/Journal";
    const TEMPLATES = "Central/Configs/Templates";
    const BAD_ROOT_NAMES = ["Zettels", "Zettels (Pool)", "Zettel"];

    // DEADLOCK FIX: Removemos o wait for layoutReady daqui de cima!

    try {
      const conflictFiles = vault.getFiles().filter(f => f.name.includes("sync-conflict"));
      if (conflictFiles.length > 0) {
        for (let file of conflictFiles) {
          try {
            await vault.trash(file, false); 
          } catch (e) {
            console.error(`[CNS] Erro ao excluir conflito ${file.name}:`, e);
          }
        }
      }
    } catch (e) {
      console.error("[CNS] Erro na rotina de limpeza de conflitos:", e);
    }

    async function ensureFolder(path) {
      if (vault.getAbstractFileByPath(path)) return;
      const parts = path.split("/");
      let acc = "";
      for (const seg of parts) {
        acc = acc ? `${acc}/${seg}` : seg;
        if (!vault.getAbstractFileByPath(acc)) {
          try {
            await vault.createFolder(acc);
          } catch (e) {
            console.warn(`[CNS] Pasta já existe ou erro ao criar: ${acc}`);
          }
        }
      }
    }

    async function ensureNote(targetPath, templateName, fallbackContent) {
      const targetFile = vault.getAbstractFileByPath(targetPath);
      if (targetFile) return targetFile; 

      const basename = targetPath.split("/").pop().replace(".md", "");
      const folderPath = targetPath.split("/").slice(0, -1).join("/");
      await ensureFolder(folderPath);

      const allFilesWithSameName = vault.getFiles().filter(f => f.name === basename + ".md");
      
      const lostFile = allFilesWithSameName.find(f => {
          const rootFolder = f.path.split("/")[0];
          return !f.path.includes("/") || BAD_ROOT_NAMES.includes(rootFolder);
      });

      if (lostFile) {
          await fm.renameFile(lostFile, targetPath);
          return lostFile;
      }

      const templateFile = vault.getAbstractFileByPath(`${TEMPLATES}/${templateName}`);
      let targetFolder = vault.getAbstractFileByPath(folderPath);

      let newFile;
      if (templateFile) {
          if (!targetFolder) targetFolder = vault.getRoot();
          newFile = await tp.file.create_new(templateFile, basename, false, targetFolder);
      } else {
          newFile = await vault.create(targetPath, fallbackContent);
      }
      return newFile;
    }

    const now = m();
    const monthStart = now.clone().startOf("month");
    const YEAR = monthStart.format("YYYY");
    const MM = monthStart.format("MM");
    const MONTH_NAME = monthStart.clone().locale("en").format("MMMM");
    const MONTH_NAME_L = MONTH_NAME.toLowerCase();

    const currentDayOfMonth = now.date();
    const firstDayOfMonthISO = monthStart.isoWeekday(); 
    const weekNumVal = Math.ceil((currentDayOfMonth + firstDayOfMonthISO - 1) / 7);
    const weekOfMonth = String(weekNumVal).padStart(2, "0");

    const YEAR_DIR = `${BASE_ROOT}/${YEAR}`;
    const YEAR_MD = `${YEAR_DIR}/${YEAR}-Y.md`;

    const MONTH_DIR = `${YEAR_DIR}/${MONTH_NAME}-${MM}`;
    const MONTH_MD = `${MONTH_DIR}/${MONTH_NAME_L}-${MM}.md`;

    const WEEK_DIR = `${MONTH_DIR}/Week-${weekOfMonth}`;
    const WEEK_MD = `${WEEK_DIR}/week-${weekOfMonth}.md`;

    const DAILY_BASENAME = now.format("DD-MM-YYYY");
    const DAILY_MD = `${WEEK_DIR}/${DAILY_BASENAME}.md`;

    const FALLBACK = {
      annual: `---\nyear: ${YEAR}\n---\n# 🧭 ${YEAR}\n`,
      monthly: `---\nmonth: ${YEAR}-${MM}\n---\n# 🌕 ${MONTH_NAME} ${YEAR}\n`,
      weekly: `---\nweek: ${now.format("GGGG-[W]WW")}\n---\n# 📆 Week ${weekOfMonth} — ${MONTH_NAME} ${YEAR}\n`,
      daily: `---\ndate: ${DAILY_BASENAME}\n---\n# 🌅 ${now.format("DD/MM/YYYY")}\n`,
    };

    await ensureNote(YEAR_MD, "Annual.md", FALLBACK.annual);
    await ensureNote(MONTH_MD, "Monthly.md", FALLBACK.monthly);
    await ensureNote(WEEK_MD, "Weekly.md", FALLBACK.weekly);
    const dailyFile = await ensureNote(DAILY_MD, "Daily.md", FALLBACK.daily);

    if (dailyFile) {
        // Agora sim, esperamos o layoutReady apenas para abrir o arquivo!
        if (!app.workspace.layoutReady) {
            await new Promise((resolve) => app.workspace.onLayoutReady(() => resolve()));
        }
        
        // Timeout para garantir que as abas antigas tenham carregado os arquivos
        await new Promise((resolve) => setTimeout(resolve, 800));
        
        // Verifica se a nota diária já está aberta em alguma aba
        let existingLeaf = null;
        app.workspace.iterateAllLeaves((leaf) => {
            if (leaf.view && leaf.view.file && leaf.view.file.path === dailyFile.path) {
                existingLeaf = leaf;
            }
        });

        // Verifica se a aba atual é a própria startup.md (para reutilizá-la)
        const activeLeaf = app.workspace.getLeaf(false);
        const isStartup = activeLeaf && activeLeaf.view && activeLeaf.view.file && activeLeaf.view.file.name === "startup.md";

        if (existingLeaf) {
            app.workspace.setActiveLeaf(existingLeaf, { focus: true });
            if (isStartup) activeLeaf.detach(); // Fecha a aba do startup
        } else {
            if (isStartup) {
                await activeLeaf.openFile(dailyFile);
            } else {
                await app.workspace.getLeaf(true).openFile(dailyFile);
            }
        }
    }
    
  } catch (err) {
    console.error("❌ createNotesSystem erro geral:", err);
  } finally {
    window.__CNS_RUNNING__ = false;
  }
};
