const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('desktop', {
  data: () => ipcRenderer.invoke('data'),
  dayData: (date) => ipcRenderer.invoke('dayData', date),
  toggle: (idx) => ipcRenderer.invoke('toggle', idx),
  collapse: () => ipcRenderer.invoke('collapse'),
  reload: () => ipcRenderer.invoke('reload'),
  saveCustom: (date, payload) => ipcRenderer.invoke('saveCustom', date, payload),
  resetCustom: (date) => ipcRenderer.invoke('resetCustom', date),
  close: () => ipcRenderer.send('close'),
  folder: () => ipcRenderer.send('folder'),
  move: () => {},
  log: () => {},
});
