import { checkAnswer, fetchTrainerConfig, fetchTrainers, launchBlock } from "./api.js";
import { SessionStore } from "./sessionState.js";

const store = new SessionStore();

const tabsContainer = document.getElementById("trainer-tabs");
const tabsError = document.getElementById("tabs-error");
const configError = document.getElementById("config-error");
const trainerTitle = document.getElementById("trainer-title");
const trainerVersion = document.getElementById("trainer-version");
const caseCheckToggle = document.getElementById("case-check-toggle");
const prepositionCheatsheet = document.getElementById("preposition-cheatsheet");
const prepAkkList = document.getElementById("prep-akk-list");
const prepDatList = document.getElementById("prep-dat-list");
const prepAkkDatList = document.getElementById("prep-akkdat-list");
const launchForm = document.getElementById("block-launch-form");
const problemModeInput = document.getElementById("problem-mode");
const blockSizeInput = document.getElementById("block-size");
const launchButton = document.getElementById("launch-button");
const launchStatus = document.getElementById("launch-status");
const launchError = document.getElementById("launch-error");
const sessionPanel = document.getElementById("session-panel");
const sessionProgress = document.getElementById("session-progress");
const questionCard = document.getElementById("question-card");
const questionBase = document.getElementById("question-base");
const questionTranslation = document.getElementById("question-translation");
const translationToggle = document.getElementById("translation-toggle");
const prepositionOptions = document.getElementById("preposition-options");
const caseSection = document.getElementById("case-section");
const caseOptions = document.getElementById("case-options");
const questionActionButton = document.getElementById("question-action-button");
const questionError = document.getElementById("question-error");
const answerFeedback = document.getElementById("answer-feedback");
const feedbackCorrectPhrase = document.getElementById("feedback-correct-phrase");
const feedbackExampleDe = document.getElementById("feedback-example-de");
const feedbackExampleRu = document.getElementById("feedback-example-ru");
const sessionComplete = document.getElementById("session-complete");

const CASE_VALUES = ["Dat", "Akk"];
const PREPOSITION_GROUPS = {
  akk: ["gegen", "um", "durch", "für", "ohne", "bis"],
  dat: ["bei", "mit", "nach", "von", "zu", "aus", "seit", "außer", "gegenüber"],
  akkDat: ["an", "auf", "in", "unter", "vor", "hinter", "neben", "über", "zwischen"],
};

function currentQuestion() {
  const state = store.getState();
  return state.session.items[state.session.currentIndex] || null;
}

function renderErrors() {
  const state = store.getState();
  tabsError.hidden = !state.tabsError;
  tabsError.textContent = state.tabsError;
  configError.hidden = !state.configError;
  configError.textContent = state.configError;
  launchError.hidden = !state.launchError;
  launchError.textContent = state.launchError;

  questionError.hidden = !state.session.questionError;
  questionError.textContent = state.session.questionError;
}

function renderTabs() {
  const state = store.getState();
  tabsContainer.innerHTML = "";
  state.trainers.forEach((trainer) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "tab-btn";
    button.textContent = trainer.title || trainer.id;
    if (trainer.id === state.activeTrainerId) {
      button.classList.add("active");
    }
    button.addEventListener("click", () => setActiveTrainer(trainer.id));
    tabsContainer.appendChild(button);
  });
}

function fillCheatsheetList(container, values) {
  container.innerHTML = "";
  values.forEach((value) => {
    const li = document.createElement("li");
    li.textContent = value;
    container.appendChild(li);
  });
}

function renderTrainerMetaAndCheatsheet() {
  const state = store.getState();
  if (!state.trainerConfig) {
    prepositionCheatsheet.hidden = true;
    return;
  }

  const payload = state.trainerConfig;
  trainerTitle.textContent = payload.trainer.title || payload.trainer.id;
  trainerVersion.textContent = `v${payload.config.version}`;
  trainerVersion.hidden = false;

  fillCheatsheetList(prepAkkList, PREPOSITION_GROUPS.akk);
  fillCheatsheetList(prepDatList, PREPOSITION_GROUPS.dat);
  fillCheatsheetList(prepAkkDatList, PREPOSITION_GROUPS.akkDat);
  prepositionCheatsheet.hidden = false;
}

function renderLaunchControls() {
  const state = store.getState();
  caseCheckToggle.checked = state.caseCheckEnabled;
  problemModeInput.checked = state.launchForm.problemMode;
  blockSizeInput.value = String(state.launchForm.blockSize);
  launchButton.disabled = state.launchLoading;
  launchStatus.hidden = !state.launchLoading;
  launchStatus.textContent = state.launchLoading ? "Starting block..." : "";

  launchForm.querySelectorAll("input[name='mode']").forEach((input) => {
    input.checked = input.value === state.launchForm.mode;
  });
}

function renderOptionButtons(container, values, selectedValue, checked, feedbackMeta) {
  container.innerHTML = "";
  const selected = selectedValue;
  const correct = feedbackMeta ? feedbackMeta.correctValue : null;
  values.forEach((value) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "option-btn";
    btn.textContent = value;

    if (value === selectedValue) {
      btn.classList.add("selected");
    }

    if (checked && correct !== null) {
      if (value === correct) {
        btn.classList.add("result-correct");
      } else if (value === selected && selected !== correct) {
        btn.classList.add("result-wrong");
      }
    }

    btn.addEventListener("click", () => {
      if (store.getState().session.checked || store.getState().session.completed) {
        return;
      }
      const patch =
        container === prepositionOptions
          ? { selectedPreposition: value, questionError: "" }
          : { selectedCase: value, questionError: "" };
      store.setSessionPatch(patch);
      render();
    });
    container.appendChild(btn);
  });
}

function renderQuestionCard() {
  const state = store.getState();
  const question = currentQuestion();
  if (!question || state.session.completed) {
    questionCard.hidden = true;
    sessionComplete.hidden = !state.session.completed;
    return;
  }

  questionCard.hidden = false;
  sessionComplete.hidden = true;
  questionBase.textContent = question.base;
  questionTranslation.hidden = !state.session.showTranslation;
  questionTranslation.textContent = question.translation;
  translationToggle.textContent = state.session.showTranslation ? "Hide Translation" : "Show Translation";

  const choices = question.preposition_options || [];
  renderOptionButtons(
    prepositionOptions,
    choices,
    state.session.selectedPreposition,
    state.session.checked,
    state.session.checkResult
      ? { correctValue: state.session.checkResult.correct_answer.preposition }
      : null,
  );
  caseSection.hidden = !state.caseCheckEnabled;
  renderOptionButtons(
    caseOptions,
    CASE_VALUES,
    state.session.selectedCase,
    state.caseCheckEnabled && state.session.checked,
    state.session.checkResult && state.session.checkResult.case_checked
      ? { correctValue: state.session.checkResult.correct_answer.case }
      : null,
  );

  questionActionButton.disabled = state.session.checking;
  questionActionButton.textContent = state.session.checked ? "Next" : "Check";
}

function renderFeedback() {
  const state = store.getState();
  const result = state.session.checkResult;
  if (!state.session.checked || !result) {
    answerFeedback.hidden = true;
    return;
  }

  answerFeedback.hidden = false;
  const fallbackPhrase = `${result.correct_answer.preposition} + ${result.correct_answer.case}.`;
  const correctPhrase = result.correct_phrase || fallbackPhrase;
  const exampleDe = result.example_de || "";
  const exampleRu = result.example_ru || "";
  feedbackCorrectPhrase.textContent = `Correct: ${correctPhrase}`;
  feedbackExampleDe.textContent = exampleDe;
  feedbackExampleRu.textContent = exampleRu;
}

function renderSession() {
  const state = store.getState();
  if (!state.session.items.length) {
    sessionPanel.hidden = true;
    return;
  }

  sessionPanel.hidden = false;
  sessionProgress.textContent = state.session.completed
    ? `Completed ${state.session.items.length} of ${state.session.items.length}`
    : `Question ${state.session.currentIndex + 1} of ${state.session.items.length}`;

  renderQuestionCard();
  renderFeedback();
}

function render() {
  renderErrors();
  renderTabs();
  renderTrainerMetaAndCheatsheet();
  renderLaunchControls();
  renderSession();
}

function resetQuestionState() {
  store.setSessionPatch({
    selectedPreposition: "",
    selectedCase: "",
    checked: false,
    checkResult: null,
    questionError: "",
    checking: false,
    showTranslation: false,
  });
}

async function setActiveTrainer(trainerId) {
  store.setActiveTrainerId(trainerId);
  store.setConfigError("");
  store.setLaunchError("");
  store.setSession([], 0);
  render();

  try {
    const payload = await fetchTrainerConfig(trainerId);
    store.setTrainerConfig(payload);
    const preferredMode = (payload.config.modes || []).includes("learn") ? "learn" : "test";
    store.setLaunchFormPatch({ mode: preferredMode });
  } catch (error) {
    store.setTrainerConfig(null);
    store.setConfigError(`Failed to load trainer config: ${error.message}`);
  }
  render();
}

async function startBlock() {
  const state = store.getState();
  if (!state.activeTrainerId) {
    return;
  }

  store.setLaunchLoading(true);
  store.setLaunchError("");
  render();

  try {
    const payload = await launchBlock(state.activeTrainerId, {
      mode: state.launchForm.mode,
      problem_mode: state.launchForm.problemMode,
      block_size: state.launchForm.blockSize,
    });
    store.setSession(payload.items || [], 0);
  } catch (error) {
    store.setLaunchError(`Failed to start block: ${error.message}`);
  } finally {
    store.setLaunchLoading(false);
    render();
  }
}

async function onQuestionAction() {
  const state = store.getState();
  const question = currentQuestion();
  if (!question || state.session.completed) {
    return;
  }

  if (!state.session.checked) {
    if (!state.session.selectedPreposition) {
      store.setSessionPatch({ questionError: "Select preposition before checking." });
      render();
      return;
    }
    if (state.caseCheckEnabled && !state.session.selectedCase) {
      store.setSessionPatch({ questionError: "Select case before checking." });
      render();
      return;
    }

    store.setSessionPatch({ checking: true, questionError: "" });
    render();
    try {
      const result = await checkAnswer(state.activeTrainerId, {
        item_id: question.id,
        preposition: state.session.selectedPreposition,
        case: state.caseCheckEnabled ? state.session.selectedCase : null,
        check_case: state.caseCheckEnabled,
      });
      store.setSessionPatch({
        checked: true,
        checkResult: result,
        checking: false,
      });
    } catch (error) {
      store.setSessionPatch({
        checking: false,
        questionError: `Check failed: ${error.message}`,
      });
    }
    render();
    return;
  }

  const nextIndex = state.session.currentIndex + 1;
  if (nextIndex >= state.session.items.length) {
    store.setSessionPatch({
      completed: true,
      questionError: "",
      checkResult: null,
    });
  } else {
    store.setSessionPatch({ currentIndex: nextIndex });
    resetQuestionState();
  }
  render();
}

function bindLaunchFormEvents() {
  launchForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    await startBlock();
  });

  launchForm.querySelectorAll("input[name='mode']").forEach((input) => {
    input.addEventListener("change", () => {
      if (input.checked) {
        store.setLaunchFormPatch({ mode: input.value });
      }
    });
  });

  problemModeInput.addEventListener("change", () => {
    store.setLaunchFormPatch({ problemMode: problemModeInput.checked });
  });

  blockSizeInput.addEventListener("change", () => {
    const parsed = Number.parseInt(blockSizeInput.value, 10);
    const nextValue = Number.isFinite(parsed) && parsed > 0 ? parsed : 1;
    store.setLaunchFormPatch({ blockSize: nextValue });
    blockSizeInput.value = String(nextValue);
  });
}

function bindQuestionEvents() {
  translationToggle.addEventListener("click", () => {
    const state = store.getState();
    store.setSessionPatch({ showTranslation: !state.session.showTranslation });
    render();
  });

  questionActionButton.addEventListener("click", async () => {
    await onQuestionAction();
  });

  caseCheckToggle.addEventListener("change", () => {
    const state = store.getState();
    store.setCaseCheckEnabled(caseCheckToggle.checked);
    if (!state.session.checked) {
      store.setSessionPatch({
        selectedCase: "",
        questionError: "",
        checked: false,
        checkResult: null,
      });
    }
    render();
  });
}

async function bootstrap() {
  bindLaunchFormEvents();
  bindQuestionEvents();
  render();

  try {
    const trainers = await fetchTrainers();
    store.setTrainers(trainers);
    store.setTabsError("");
    if (!trainers.length) {
      store.setTabsError("No trainers available.");
      render();
      return;
    }
    await setActiveTrainer(trainers[0].id);
  } catch (error) {
    store.setTabsError(`Failed to load trainers: ${error.message}`);
    render();
  }
}

bootstrap();
