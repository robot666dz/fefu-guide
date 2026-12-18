var th;try{th=localStorage.admTheme}catch(e){}document.documentElement.dataset.theme=th||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")
