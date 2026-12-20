const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('rbcDesktopStorage', {
  load: () => ipcRenderer.invoke('rbc-storage-load'),
  save: (data) => ipcRenderer.invoke('rbc-storage-save', data)
});
