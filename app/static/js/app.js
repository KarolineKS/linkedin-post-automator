let isRecording = false;
let mediaRecorder = null;
let audioChunks = [];
let selectedFiles = [];
let pesquisaResultado = null;

const form = document.getElementById('postForm');
const temaInput = document.getElementById('tema');
const searchInput = document.getElementById('searchQuery');
const fotosInput = document.getElementById('fotos');
const fileList = document.getElementById('fileList');
const fileUploadArea = document.getElementById('fileUploadArea');
const result = document.getElementById('result');
const resultContent = document.getElementById('resultContent');
const btnGerar = document.getElementById('btnGerar');
const btnSearch = document.getElementById('btnSearch');
const btnRecord = document.getElementById('btnRecord');
const recordingStatus = document.getElementById('recordingStatus');
const searchStatus = document.getElementById('searchStatus');

const iconSearch = '<svg class="btn-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"></circle><path d="M21 21l-4.35-4.35"></path></svg>';
const iconMic = '<svg class="btn-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path><path d="M19 10v2a7 7 0 0 1-14 0v-2"></path><line x1="12" y1="19" x2="12" y2="23"></line><line x1="8" y1="23" x2="16" y2="23"></line></svg>';
const iconStop = '<svg class="btn-icon" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12" rx="2"></rect></svg>';
const iconSparkle = '<svg class="btn-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>';
const iconLoading = '<svg class="btn-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="2" x2="12" y2="6"></line><line x1="12" y1="18" x2="12" y2="22"></line><line x1="4.93" y1="4.93" x2="7.76" y2="7.76"></line><line x1="16.24" y1="16.24" x2="19.07" y2="19.07"></line><line x1="2" y1="12" x2="6" y2="12"></line><line x1="18" y1="12" x2="22" y2="12"></line><line x1="4.93" y1="19.07" x2="7.76" y2="16.24"></line><line x1="16.24" y1="7.76" x2="19.07" y2="4.93"></line></svg>';
const iconFile = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>';
const iconCheck = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>';
const iconClose = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>';

fotosInput.addEventListener('change', function(e) {
    selectedFiles = Array.from(e.target.files);
    updateFileList();
    updateFileUploadArea();
});

fileUploadArea.addEventListener('dragover', function(e) {
    e.preventDefault();
    fileUploadArea.style.borderColor = 'var(--color-primary)';
    fileUploadArea.style.background = 'rgba(10, 102, 194, 0.05)';
});

fileUploadArea.addEventListener('dragleave', function(e) {
    e.preventDefault();
    fileUploadArea.style.borderColor = 'var(--color-border)';
    fileUploadArea.style.background = 'var(--color-bg)';
});

fileUploadArea.addEventListener('drop', function(e) {
    e.preventDefault();
    fileUploadArea.style.borderColor = 'var(--color-border)';
    fileUploadArea.style.background = 'var(--color-bg)';
    
    const files = Array.from(e.dataTransfer.files).filter(file => file.type.startsWith('image/'));
    if (files.length > 0) {
        selectedFiles = [...selectedFiles, ...files];
        const dt = new DataTransfer();
        selectedFiles.forEach(file => dt.items.add(file));
        fotosInput.files = dt.files;
        updateFileList();
        updateFileUploadArea();
        showMessage(`${files.length} imagem(ns) adicionada(s)`, 'success');
    }
});

function updateFileList() {
    fileList.innerHTML = '';
    if (selectedFiles.length === 0) {
        fileList.style.display = 'none';
        return;
    }
    
    fileList.style.display = 'block';
    selectedFiles.forEach((file, index) => {
        const div = document.createElement('div');
        div.className = 'file-item';
        div.innerHTML = `
            <span>${iconFile} ${file.name} <small style="color: var(--color-text-muted);">(${formatFileSize(file.size)})</small></span>
            <span class="remove-file" data-index="${index}" title="Remover">${iconClose}</span>
        `;
        fileList.appendChild(div);
    });
}

function updateFileUploadArea() {
    const uploadContent = fileUploadArea.querySelector('.file-upload-content');
    if (selectedFiles.length > 0) {
        uploadContent.innerHTML = `
            <span class="file-upload-icon">${iconCheck}</span>
            <span class="file-upload-text">${selectedFiles.length} imagem(ns) selecionada(s)</span>
            <span class="file-upload-hint">Clique para adicionar mais ou arraste novas imagens</span>
        `;
    } else {
        uploadContent.innerHTML = `
            <span class="file-upload-icon">${iconFile}</span>
            <span class="file-upload-text">Clique para selecionar ou arraste imagens aqui</span>
            <span class="file-upload-hint">Múltiplas imagens suportadas</span>
        `;
    }
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function removerArquivo(index) {
    selectedFiles.splice(index, 1);
    const dt = new DataTransfer();
    selectedFiles.forEach(file => dt.items.add(file));
    fotosInput.files = dt.files;
    updateFileList();
    updateFileUploadArea();
}

async function pesquisar() {
    const query = searchInput.value.trim();
    if (!query) {
        showMessage('Digite algo para pesquisar!', 'error');
        searchInput.focus();
        return;
    }
    
    btnSearch.disabled = true;
    btnSearch.innerHTML = `${iconLoading}<span class="btn-text">Pesquisando...</span>`;
    searchInput.disabled = true;
    searchStatus.textContent = 'Buscando informações...';
    searchStatus.className = 'tool-status';
    
    try {
        const response = await fetch('/api/v1/tools/pesquisar', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({query: query})
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        if (data.success) {
            // Extrai apenas o resultado da pesquisa (remove o prefixo "Baseado nas seguintes informações pesquisadas")
            let resultadoPesquisa = data.resultado;
            if (resultadoPesquisa.includes('Baseado nas seguintes informações pesquisadas:')) {
                resultadoPesquisa = resultadoPesquisa.split('Baseado nas seguintes informações pesquisadas:')[1].trim();
            }
            if (resultadoPesquisa.includes('Crie um post profissional para o LinkedIn sobre:')) {
                resultadoPesquisa = resultadoPesquisa.split('Crie um post profissional para o LinkedIn sobre:')[0].trim();
            }
            
            // Armazena o resultado da pesquisa para usar na geração do post
            pesquisaResultado = resultadoPesquisa;
            
            // Preserva o tema atual e adiciona a pesquisa abaixo
            const temaAtual = temaInput.value.trim();
            if (temaAtual) {
                // Extrai o tema original (remove seções de pesquisa e transcrição anteriores)
                let temaOriginal = temaAtual;
                
                // Remove seção de pesquisa anterior se existir
                if (temaOriginal.includes('--- Informações pesquisadas ---')) {
                    temaOriginal = temaOriginal.split('--- Informações pesquisadas ---')[0].trim();
                }
                
                // Remove seção de transcrição se existir
                if (temaOriginal.includes('--- Transcrição de áudio ---')) {
                    temaOriginal = temaOriginal.split('--- Transcrição de áudio ---')[0].trim();
                }
                
                // Adiciona a nova pesquisa ao tema original
                temaInput.value = temaOriginal + '\n\n--- Informações pesquisadas ---\n\n' + resultadoPesquisa;
            } else {
                // Se não tem tema, apenas adiciona a pesquisa
                temaInput.value = '--- Informações pesquisadas ---\n\n' + resultadoPesquisa;
            }
            
            searchStatus.textContent = 'Pesquisa concluída!';
            searchStatus.className = 'tool-status success';
            showMessage('Pesquisa concluída! Informações adicionadas ao tema.', 'success');
            
            temaInput.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            temaInput.focus();
        } else {
            const errorMsg = data.error || 'Erro desconhecido';
            searchStatus.textContent = 'Erro: ' + errorMsg;
            searchStatus.className = 'tool-status error';
            showMessage('Erro na pesquisa: ' + errorMsg, 'error');
            pesquisaResultado = null;
        }
    } catch (error) {
        console.error('Erro ao pesquisar:', error);
        const errorMsg = error.message || 'Erro desconhecido';
        searchStatus.textContent = 'Erro na pesquisa';
        searchStatus.className = 'tool-status error';
        showMessage('Erro ao pesquisar: ' + errorMsg, 'error');
        pesquisaResultado = null;
    } finally {
        btnSearch.disabled = false;
        btnSearch.innerHTML = `${iconSearch}<span class="btn-text">Pesquisar</span>`;
        searchInput.disabled = false;
    }
}

let audioStream = null;

async function toggleRecording() {
    if (!isRecording) {
        try {
            audioStream = await navigator.mediaDevices.getUserMedia({ 
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    autoGainControl: true
                } 
            });
            
            let options = {};
            const mimeTypes = [
                'audio/webm;codecs=opus',
                'audio/webm',
                'audio/ogg;codecs=opus',
                'audio/mp4'
            ];
            
            for (const mimeType of mimeTypes) {
                if (MediaRecorder.isTypeSupported(mimeType)) {
                    options.mimeType = mimeType;
                    break;
                }
            }
            
            mediaRecorder = new MediaRecorder(audioStream, options);
            audioChunks = [];
            
            mediaRecorder.ondataavailable = (event) => {
                if (event.data && event.data.size > 0) {
                    audioChunks.push(event.data);
                }
            };
            
            mediaRecorder.onerror = (event) => {
                console.error('Erro no MediaRecorder:', event.error);
                recordingStatus.textContent = 'Erro na gravação: ' + event.error.message;
                recordingStatus.className = 'tool-status error';
            };
            
            mediaRecorder.onstop = async () => {
                if (audioChunks.length === 0) {
                    recordingStatus.textContent = 'Erro: Nenhum áudio foi gravado';
                    recordingStatus.className = 'tool-status error';
                    showMessage('Erro: Nenhum áudio foi gravado. Tente novamente.', 'error');
                    audioStream.getTracks().forEach(track => track.stop());
                    return;
                }
                
                const mimeType = mediaRecorder.mimeType || 'audio/webm';
                const audioBlob = new Blob(audioChunks, { type: mimeType });
                
                if (audioBlob.size === 0) {
                    recordingStatus.textContent = 'Erro: Áudio vazio';
                    recordingStatus.className = 'tool-status error';
                    showMessage('Erro: Áudio vazio. Tente gravar novamente.', 'error');
                    audioStream.getTracks().forEach(track => track.stop());
                    return;
                }
                
                await enviarAudio(audioBlob, mimeType);
                audioStream.getTracks().forEach(track => track.stop());
                audioStream = null;
            };
            
            mediaRecorder.start(100);
            isRecording = true;
            btnRecord.innerHTML = `${iconStop}<span class="btn-text">Parar Gravação</span>`;
            btnRecord.classList.add('recording');
            recordingStatus.textContent = 'Gravando... Fale agora';
            recordingStatus.className = 'tool-status';
        } catch (error) {
            console.error('Erro ao acessar microfone:', error);
            recordingStatus.textContent = 'Erro ao acessar microfone';
            recordingStatus.className = 'tool-status error';
            showMessage('Erro ao acessar o microfone. Certifique-se de permitir o acesso.', 'error');
        }
    } else {
        if (mediaRecorder && mediaRecorder.state !== 'inactive') {
            mediaRecorder.stop();
        }
        isRecording = false;
        btnRecord.innerHTML = `${iconMic}<span class="btn-text">Gravar Áudio</span>`;
        btnRecord.classList.remove('recording');
        recordingStatus.textContent = 'Finalizando gravação...';
        recordingStatus.className = 'tool-status';
    }
}

async function enviarAudio(audioBlob, mimeType) {
    if (!audioBlob || audioBlob.size === 0) {
        recordingStatus.textContent = 'Erro: Áudio vazio';
        recordingStatus.className = 'tool-status error';
        showMessage('Erro: Áudio vazio ou corrompido', 'error');
        return;
    }
    
    const formData = new FormData();
    
    let extension = 'webm';
    if (mimeType.includes('webm')) {
        extension = 'webm';
    } else if (mimeType.includes('mp4') || mimeType.includes('m4a')) {
        extension = 'm4a';
    } else if (mimeType.includes('wav')) {
        extension = 'wav';
    } else if (mimeType.includes('ogg')) {
        extension = 'ogg';
    }
    
    const fileName = `audio.${extension}`;
    formData.append('audio', audioBlob, fileName);
    
    recordingStatus.textContent = 'Enviando áudio...';
    recordingStatus.className = 'tool-status';
    
    try {
        const response = await fetch('/api/v1/tools/transcrever', {
            method: 'POST',
            body: formData
        });
        
        let data;
        try {
            data = await response.json();
        } catch (parseError) {
            const text = await response.text();
            throw new Error(`Erro ${response.status}: ${text || 'Resposta inválida do servidor'}`);
        }
        
        if (!response.ok) {
            const errorMsg = data.error || `Erro HTTP ${response.status}`;
            throw new Error(errorMsg);
        }
        
        if (data.success && data.texto) {
            // Preserva o conteúdo existente e adiciona a transcrição
            const temaAtual = temaInput.value.trim();
            const textoTranscrito = data.texto.trim();
            
            if (temaAtual) {
                // Extrai o tema original (remove seções de transcrição anteriores)
                let temaOriginal = temaAtual;
                
                // Remove seção de transcrição anterior se existir
                if (temaOriginal.includes('--- Transcrição de áudio ---')) {
                    temaOriginal = temaOriginal.split('--- Transcrição de áudio ---')[0].trim();
                }
                
                // Remove seção de pesquisa se existir (para manter apenas o tema original)
                if (temaOriginal.includes('--- Informações pesquisadas ---')) {
                    temaOriginal = temaOriginal.split('--- Informações pesquisadas ---')[0].trim();
                }
                
                // Adiciona a nova transcrição ao tema original
                temaInput.value = temaOriginal + '\n\n--- Transcrição de áudio ---\n\n' + textoTranscrito;
            } else {
                // Se não tem conteúdo, apenas adiciona a transcrição
                temaInput.value = textoTranscrito;
            }
            
            recordingStatus.textContent = 'Áudio transcrito com sucesso!';
            recordingStatus.className = 'tool-status success';
            showMessage('Áudio transcrito com sucesso!', 'success');
            
            temaInput.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            temaInput.focus();
            
            setTimeout(() => {
                recordingStatus.textContent = '';
                recordingStatus.className = 'tool-status';
            }, 5000);
        } else {
            const errorMsg = data.error || 'Erro desconhecido ao transcrever';
            recordingStatus.textContent = 'Erro: ' + errorMsg;
            recordingStatus.className = 'tool-status error';
            showMessage('Erro ao transcrever: ' + errorMsg, 'error');
        }
    } catch (error) {
        const errorMsg = error.message || 'Erro desconhecido';
        recordingStatus.textContent = 'Erro: ' + errorMsg;
        recordingStatus.className = 'tool-status error';
        showMessage('Erro ao transcrever: ' + errorMsg, 'error');
        console.error('Erro detalhado na transcrição:', error);
    }
}

form.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const tema = temaInput.value.trim();
    if (!tema) {
        showMessage('Por favor, descreva sobre o que você quer o post!', 'error');
        return;
    }
    
    btnGerar.disabled = true;
    btnGerar.innerHTML = `${iconLoading}<span class="btn-text">Gerando...</span>`;
    result.style.display = 'block';
    resultContent.innerHTML = '<div class="loading">Gerando seu post profissional...<br><small style="color: var(--color-text-muted); margin-top: 8px; display: block;">Isso pode levar alguns segundos</small></div>';
    
    setTimeout(() => {
        result.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 100);
    
    try {
        const formData = new FormData();
        
        // Extrai o tema original (antes das seções de pesquisa/transcrição)
        let temaOriginal = tema;
        let pesquisaParaEnviar = null;
        
        // Se o tema contém seções separadas, extrai cada parte
        if (tema.includes('--- Informações pesquisadas ---')) {
            const partes = tema.split('--- Informações pesquisadas ---');
            temaOriginal = partes[0].trim();
            if (partes.length > 1) {
                pesquisaParaEnviar = partes[1].trim();
            }
        }
        
        // Remove seção de transcrição se houver
        if (temaOriginal.includes('--- Transcrição de áudio ---')) {
            temaOriginal = temaOriginal.split('--- Transcrição de áudio ---')[0].trim();
        }
        
        formData.append('tema', temaOriginal);
        formData.append('incluir_hashtags', 'false');
        
        // Usa pesquisa do campo ou a variável pesquisaResultado
        if (pesquisaParaEnviar) {
            formData.append('pesquisa_resultado', pesquisaParaEnviar);
        } else if (pesquisaResultado) {
            formData.append('pesquisa_resultado', pesquisaResultado);
        }
        
        // Adiciona imagens se houver
        if (selectedFiles.length > 0) {
            selectedFiles.forEach((file) => {
                formData.append('imagens', file);
            });
        }
        
        const response = await fetch('/api/v1/posts/gerar', {
            method: 'POST',
            body: formData
            // Não definir Content-Type - o navegador define automaticamente com boundary para multipart/form-data
        });
        
        if (!response.ok) {
            let errorMessage = `Erro HTTP ${response.status}`;
            try {
                const errorData = await response.json();
                if (errorData.detail) {
                    errorMessage = Array.isArray(errorData.detail) 
                        ? errorData.detail.map(e => e.msg || e).join(', ')
                        : errorData.detail;
                } else if (errorData.message) {
                    errorMessage = errorData.message;
                }
            } catch (e) {
                // Se não conseguir parsear JSON, usa a mensagem padrão
                errorMessage = `Erro ${response.status}: ${response.statusText}`;
            }
            throw new Error(errorMessage);
        }
        
        const data = await response.json();
        
        if (data.success) {
            // Exibe o texto do post
            let html = '<div class="post-text">' + escapeHtml(data.post) + '</div>';
            
            // Exibe imagens se houver
            if (data.imagens && data.imagens.length > 0) {
                html += '<div class="post-images">';
                data.imagens.forEach((imgBase64) => {
                    html += `<img src="${imgBase64}" alt="Imagem do post" class="post-image">`;
                });
                html += '</div>';
            }
            
            resultContent.innerHTML = html;
            
            if (selectedFiles.length > 0) {
                showMessage('Post gerado! ' + selectedFiles.length + ' imagem(ns) anexada(s).', 'success');
            } else {
                showMessage('Post gerado com sucesso!', 'success');
            }
            pesquisaResultado = null;
        } else {
            const errorMsg = data.error || 'Erro desconhecido';
            resultContent.innerHTML = '<div class="error">Erro: ' + escapeHtml(errorMsg) + '</div>';
            showMessage('Erro ao gerar post: ' + errorMsg, 'error');
        }
    } catch (error) {
        const errorMsg = error.message || 'Erro desconhecido';
        resultContent.innerHTML = '<div class="error">Erro ao gerar post: ' + escapeHtml(errorMsg) + '</div>';
        showMessage('Erro ao gerar post: ' + errorMsg, 'error');
    } finally {
        btnGerar.disabled = false;
        btnGerar.innerHTML = `${iconSparkle}<span class="btn-text">Gerar Post</span>`;
    }
});

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function copiarPost() {
    if (!resultContent) {
        showMessage('Erro: elemento de resultado não encontrado!', 'error');
        return;
    }
    const postText = resultContent.querySelector('.post-text');
    if (postText) {
        const texto = postText.textContent;
        if (texto && !texto.includes('Gerando') && !texto.includes('Erro')) {
            navigator.clipboard.writeText(texto).then(() => {
                showMessage('Post copiado!', 'success');
            }).catch(err => {
                console.error('Erro ao copiar:', err);
                showMessage('Erro ao copiar para a área de transferência', 'error');
            });
        } else {
            showMessage('Nenhum post válido para copiar!', 'error');
        }
    } else {
        showMessage('Nenhum post válido para copiar!', 'error');
    }
}

// Funções removidas: copiarComoMarkdown e limparResultado não são mais necessárias

function showMessage(msg, type) {
    const existingMessages = document.querySelectorAll('.message');
    existingMessages.forEach(m => m.remove());
    
    const div = document.createElement('div');
    div.className = `message ${type}`;
    
    let iconSvg = '';
    if (type === 'success') {
        iconSvg = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>';
    } else if (type === 'error') {
        iconSvg = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>';
    } else {
        iconSvg = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>';
    }
    
    div.innerHTML = `<span>${iconSvg}</span><span>${msg}</span>`;
    
    document.body.appendChild(div);
    
    setTimeout(() => {
        div.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => div.remove(), 300);
    }, 4000);
}

searchInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        pesquisar();
    }
});

// Event listeners para botões
document.addEventListener('DOMContentLoaded', function() {
    updateFileList();
    updateFileUploadArea();
    
    // Delegação de eventos no document
    document.addEventListener('click', function(e) {
        // Botão Copiar Post
        const btnCopiarPost = e.target.closest('#btnCopiarPost');
        if (btnCopiarPost) {
            e.preventDefault();
            e.stopPropagation();
            copiarPost();
            return;
        }
        
        // Botão Pesquisar
        const btnSearch = e.target.closest('#btnSearch');
        if (btnSearch) {
            e.preventDefault();
            e.stopPropagation();
            pesquisar();
            return;
        }
        
        // Botão Gravar
        const btnRecord = e.target.closest('#btnRecord');
        if (btnRecord) {
            e.preventDefault();
            e.stopPropagation();
            toggleRecording();
            return;
        }
        
        // Remover arquivo
        const removeBtn = e.target.closest('.remove-file');
        if (removeBtn) {
            e.preventDefault();
            e.stopPropagation();
            const index = parseInt(removeBtn.getAttribute('data-index'));
            removerArquivo(index);
            return;
        }
    });
    
    // Listeners diretos como backup
    setTimeout(function() {
        const btnCopiarPost = document.getElementById('btnCopiarPost');
        
        if (btnCopiarPost) {
            btnCopiarPost.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                copiarPost();
            };
        }
        
        if (btnSearch) {
            btnSearch.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                pesquisar();
            };
        }
        
        if (btnRecord) {
            btnRecord.onclick = function(e) {
                e.preventDefault();
                e.stopPropagation();
                toggleRecording();
            };
        }
        
        if (fileList) {
            fileList.addEventListener('click', function(e) {
                const removeBtn = e.target.closest('.remove-file');
                if (removeBtn) {
                    e.preventDefault();
                    e.stopPropagation();
                    const index = parseInt(removeBtn.getAttribute('data-index'));
                    removerArquivo(index);
                }
            });
        }
    }, 200);
});
