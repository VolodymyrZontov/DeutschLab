const DEFAULT_STATE = {
  trainers: [],
  activeTrainerId: null,
  trainerConfig: null,
  launchForm: {
    mode: "random",
    problemMode: false,
    blockSize: 5,
  },
  caseCheckEnabled: false,
  session: {
    items: [],
    currentIndex: 0,
    completed: false,
    mode: "random",
    drillMeta: null,
    drillStatus: "",
    selectedPreposition: "",
    selectedCase: "",
    checked: false,
    checkResult: null,
    questionError: "",
    checking: false,
    showTranslation: false,
  },
  launchLoading: false,
  launchError: "",
  tabsError: "",
  configError: "",
};

export class SessionStore {
  constructor() {
    this._state = JSON.parse(JSON.stringify(DEFAULT_STATE));
  }

  getState() {
    return this._state;
  }

  setTrainers(trainers) {
    this._state.trainers = trainers;
  }

  setActiveTrainerId(trainerId) {
    this._state.activeTrainerId = trainerId;
  }

  setTrainerConfig(configPayload) {
    this._state.trainerConfig = configPayload;
  }

  setTabsError(message) {
    this._state.tabsError = message;
  }

  setConfigError(message) {
    this._state.configError = message;
  }

  setLaunchFormPatch(patch) {
    this._state.launchForm = { ...this._state.launchForm, ...patch };
  }

  setCaseCheckEnabled(value) {
    this._state.caseCheckEnabled = Boolean(value);
  }

  setLaunchLoading(isLoading) {
    this._state.launchLoading = isLoading;
  }

  setLaunchError(message) {
    this._state.launchError = message;
  }

  setSession(items, currentIndex = 0, patch = {}) {
    this._state.session = {
      items,
      currentIndex,
      completed: false,
      mode: "random",
      drillMeta: null,
      drillStatus: "",
      selectedPreposition: "",
      selectedCase: "",
      checked: false,
      checkResult: null,
      questionError: "",
      checking: false,
      showTranslation: false,
      ...patch,
    };
  }

  setSessionPatch(patch) {
    this._state.session = { ...this._state.session, ...patch };
  }
}
