const { createApp, ref, onMounted } = Vue;

createApp({
    setup() {
        // 页面状态
        const activeTab = ref('upload');
        
        // 文件管理状态
        const files = ref([]);
        const selectedFile = ref(null);
        const fileInput = ref(null);
        
        // 本体数据
        const ontology = ref({ entities: [], relationships: [] });
        const searchQuery = ref('');
        
        // API基础URL
        const API_BASE = 'http://localhost:8000';
        
        // 初始化数据
        onMounted(() => {
            fetchFiles();
            fetchOntology();
        });
        
        // 文件管理方法
        const handleFileChange = (event) => {
            selectedFile.value = event.target.files[0];
        };
        
        const uploadFile = async () => {
            if (!selectedFile.value) return;
            
            const formData = new FormData();
            formData.append('file', selectedFile.value);
            
            try {
                const response = await fetch(`${API_BASE}/files/upload`, {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    alert('文件上传成功！');
                    fileInput.value.value = '';
                    selectedFile.value = null;
                    await fetchFiles(); // 刷新文件列表
                } else {
                    alert('文件上传失败！');
                }
            } catch (error) {
                console.error('上传错误:', error);
                alert('文件上传失败！');
            }
        };
        
        const fetchFiles = async () => {
            try {
                const response = await fetch(`${API_BASE}/files/list`);
                if (response.ok) {
                    files.value = await response.json();
                }
            } catch (error) {
                console.error('获取文件列表失败:', error);
            }
        };
        
        const deleteFile = async (fileId) => {
            if (!confirm('确定要删除这个文件吗？')) return;
            
            try {
                const response = await fetch(`${API_BASE}/files/${fileId}`, {
                    method: 'DELETE'
                });
                
                if (response.ok) {
                    alert('文件删除成功！');
                    await fetchFiles(); // 刷新文件列表
                } else {
                    alert('文件删除失败！');
                }
            } catch (error) {
                console.error('删除文件失败:', error);
                alert('文件删除失败！');
            }
        };
        
        const extractFromFile = async (file) => {
            // 这里应该先读取文件内容，然后调用提取API
            // 由于前端无法直接读取服务器上的文件，这里简化处理
            alert(`开始从文件 ${file.filename} 中提取本体...`);
            
            // 模拟提取过程
            setTimeout(async () => {
                await fetchOntology(); // 更新本体数据
                activeTab.value = 'ontology'; // 切换到本体管理页面
            }, 1000);
        };
        
        // 本体管理方法
        const fetchOntology = async () => {
            try {
                const response = await fetch(`${API_BASE}/ontology`);
                if (response.ok) {
                    ontology.value = await response.json();
                }
            } catch (error) {
                console.error('获取本体数据失败:', error);
            }
        };
        
        const searchOntology = async () => {
            if (!searchQuery.value.trim()) {
                await fetchOntology();
                return;
            }
            
            try {
                const response = await fetch(`${API_BASE}/ontology/search?query=${encodeURIComponent(searchQuery.value)}`);
                if (response.ok) {
                    ontology.value = await response.json();
                }
            } catch (error) {
                console.error('搜索本体失败:', error);
            }
        };
        
        const deleteEntity = async (entityId) => {
            if (!confirm('确定要删除这个实体吗？这将同时删除相关的所有关系。')) return;
            
            try {
                const response = await fetch(`${API_BASE}/ontology/${entityId}`, {
                    method: 'DELETE'
                });
                
                if (response.ok) {
                    alert('实体删除成功！');
                    await fetchOntology(); // 刷新本体数据
                } else {
                    alert('实体删除失败！');
                }
            } catch (error) {
                console.error('删除实体失败:', error);
                alert('实体删除失败！');
            }
        };
        
        const getEntityName = (entityId) => {
            const entity = ontology.value.entities.find(e => e.id === entityId);
            return entity ? entity.name : entityId;
        };
        
        // 可视化方法
        const refreshVisualization = async () => {
            await fetchOntology();
            renderGraph();
        };
        
        const renderGraph = () => {
            // 简单的图形渲染示例
            const svg = document.getElementById('graph-svg');
            if (!svg) return;
            
            // 清除之前的图形
            svg.innerHTML = '';
            
            const entities = ontology.value.entities;
            const relationships = ontology.value.relationships;
            
            if (entities.length === 0) {
                const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
                text.setAttribute('x', '50%');
                text.setAttribute('y', '50%');
                text.setAttribute('text-anchor', 'middle');
                text.setAttribute('dominant-baseline', 'middle');
                text.textContent = '暂无数据可显示';
                text.setAttribute('fill', '#9ca3af');
                text.setAttribute('font-size', '16');
                svg.appendChild(text);
                return;
            }
            
            // 计算图形布局
            const width = svg.clientWidth || 800;
            const height = svg.clientHeight || 500;
            
            // 简单的圆形布局
            const centerX = width / 2;
            const centerY = height / 2;
            const radius = Math.min(width, height) * 0.3;
            
            // 绘制关系线
            relationships.forEach(rel => {
                const sourceIdx = entities.findIndex(e => e.id === rel.source_entity_id);
                const targetIdx = entities.findIndex(e => e.id === rel.target_entity_id);
                
                if (sourceIdx !== -1 && targetIdx !== -1) {
                    const angle1 = (sourceIdx / entities.length) * 2 * Math.PI;
                    const angle2 = (targetIdx / entities.length) * 2 * Math.PI;
                    
                    const x1 = centerX + radius * Math.cos(angle1);
                    const y1 = centerY + radius * Math.sin(angle1);
                    const x2 = centerX + radius * Math.cos(angle2);
                    const y2 = centerY + radius * Math.sin(angle2);
                    
                    const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
                    line.setAttribute('x1', x1);
                    line.setAttribute('y1', y1);
                    line.setAttribute('x2', x2);
                    line.setAttribute('y2', y2);
                    line.setAttribute('stroke', '#9ca3af');
                    line.setAttribute('stroke-width', '2');
                    svg.appendChild(line);
                    
                    // 关系标签
                    const midX = (x1 + x2) / 2;
                    const midY = (y1 + y2) / 2;
                    const label = document.createElementNS('http://www.w3.org/2000/svg', 'text');
                    label.setAttribute('x', midX);
                    label.setAttribute('y', midY);
                    label.setAttribute('text-anchor', 'middle');
                    label.setAttribute('dominant-baseline', 'middle');
                    label.setAttribute('font-size', '10');
                    label.setAttribute('fill', '#4b5563');
                    label.textContent = rel.relationship_type;
                    svg.appendChild(label);
                }
            });
            
            // 绘制节点
            entities.forEach((entity, idx) => {
                const angle = (idx / entities.length) * 2 * Math.PI;
                const x = centerX + radius * Math.cos(angle);
                const y = centerY + radius * Math.sin(angle);
                
                // 节点背景圆
                const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
                circle.setAttribute('cx', x);
                circle.setAttribute('cy', y);
                circle.setAttribute('r', 30);
                circle.setAttribute('fill', '#3b82f6');
                circle.setAttribute('stroke', '#ffffff');
                circle.setAttribute('stroke-width', '2');
                svg.appendChild(circle);
                
                // 节点文字
                const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
                text.setAttribute('x', x);
                text.setAttribute('y', y);
                text.setAttribute('text-anchor', 'middle');
                text.setAttribute('dominant-baseline', 'middle');
                text.setAttribute('font-size', '10');
                text.setAttribute('fill', '#ffffff');
                text.textContent = entity.name.substring(0, 10) + (entity.name.length > 10 ? '...' : '');
                svg.appendChild(text);
            });
        };
        
        // 辅助函数
        const formatFileSize = (bytes) => {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
        };
        
        const formatDate = (dateString) => {
            if (!dateString) return '';
            const date = new Date(dateString);
            return date.toLocaleString('zh-CN');
        };
        
        // 页面加载完成后渲染图形
        onMounted(() => {
            setTimeout(renderGraph, 500); // 延迟确保DOM已渲染
        });
        
        return {
            activeTab,
            files,
            selectedFile,
            fileInput,
            ontology,
            searchQuery,
            handleFileChange,
            uploadFile,
            fetchFiles,
            deleteFile,
            extractFromFile,
            fetchOntology,
            searchOntology,
            deleteEntity,
            getEntityName,
            refreshVisualization,
            formatFileSize,
            formatDate
        };
    }
}).mount('#app');