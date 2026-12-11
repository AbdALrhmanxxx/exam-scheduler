/**
 * Employee Scheduler - Main Application Logic
 * Handles all UI interactions and Eel backend calls
 */

// ==================== State Management ====================
const AppState = {
    doctorsLoaded: false,
    employeesLoaded: false,
    periodsData: [],
    scheduleGenerated: false,
    currentTab: 'data',
    selectedPeriodIndex: -1,
    rooms: [],
    config: {
        operation_mode: 'doctors_and_employees',
        chief_qualification_required: false,
        rooms: []
    }
};

// ==================== Initialization ====================
document.addEventListener('DOMContentLoaded', async () => {
    console.log('🚀 Employee Scheduler initializing...');
    
    // Set today's date
    const dateInput = document.getElementById('scheduleDate');
    if (dateInput) {
        dateInput.value = getTodayFormatted();
    }
    
    // Load configuration from backend
    await loadConfiguration();
    
    // Load default periods
    await loadDefaultPeriods();
    
    // Check if files were previously loaded
    await checkFilesLoaded();
    
    // Update UI based on mode
    updateModeUI();
    
    console.log('✅ Initialization complete');
});

// ==================== Configuration ====================
async function loadConfiguration() {
    try {
        AppState.config = await eel.get_config()();
        AppState.rooms = AppState.config.rooms || [];
        updateRoomsCount();
        console.log('Configuration loaded:', AppState.config);
    } catch (error) {
        console.error('Error loading configuration:', error);
    }
}

async function saveConfiguration() {
    try {
        await eel.save_app_config(AppState.config)();
        console.log('Configuration saved');
    } catch (error) {
        console.error('Error saving configuration:', error);
    }
}

function updateModeUI() {
    const mode = AppState.config.operation_mode;
    const modeBanner = document.getElementById('modeBanner');
    const modeIcon = modeBanner.querySelector('.mode-icon');
    const modeText = document.getElementById('modeText');
    const employeesCard = document.getElementById('employeesCard');
    
    if (mode === 'doctors_only') {
        modeIcon.textContent = '👨‍⚕️';
        modeText.textContent = 'وضع: دكاترة فقط';
        modeBanner.classList.add('doctors-only');
        modeBanner.classList.remove('doctors-and-employees');
        
        // Hide employees card
        if (employeesCard) {
            employeesCard.style.display = 'none';
        }
    } else {
        modeIcon.textContent = '👥';
        modeText.textContent = 'وضع: دكاترة وموظفين';
        modeBanner.classList.add('doctors-and-employees');
        modeBanner.classList.remove('doctors-only');
        
        // Show employees card
        if (employeesCard) {
            employeesCard.style.display = 'block';
        }
    }
    
    // Update settings modal
    const doctorsOnlyRadio = document.querySelector('input[value="doctors_only"]');
    const doctorsAndEmployeesRadio = document.querySelector('input[value="doctors_and_employees"]');
    
    if (doctorsOnlyRadio && doctorsAndEmployeesRadio) {
        doctorsOnlyRadio.checked = mode === 'doctors_only';
        doctorsAndEmployeesRadio.checked = mode === 'doctors_and_employees';
    }
    
    // Update chief qualification section visibility
    const chiefQualSection = document.getElementById('chiefQualSection');
    if (chiefQualSection) {
        chiefQualSection.style.display = mode === 'doctors_only' ? 'block' : 'none';
    }
    
    // Update chief qualification checkbox
    const chiefQualCheckbox = document.getElementById('chiefQualRequired');
    if (chiefQualCheckbox) {
        chiefQualCheckbox.checked = AppState.config.chief_qualification_required;
    }
}

function updateRoomsCount() {
    const roomsCountEl = document.getElementById('roomsCount');
    if (roomsCountEl) {
        roomsCountEl.textContent = AppState.rooms.length;
    }
}

// ==================== Settings Modal ====================
function openSettingsModal() {
    const modal = document.getElementById('settingsModal');
    modal.classList.add('active');
    lockBodyScroll();
    updateModeUI();
}

function closeSettingsModal() {
    const modal = document.getElementById('settingsModal');
    modal.classList.remove('active');
    unlockBodyScroll();
}

async function changeOperationMode(mode) {
    AppState.config.operation_mode = mode;
    
    // Auto-set chief qualification for doctors_only mode
    if (mode === 'doctors_only') {
        AppState.config.chief_qualification_required = true;
    } else {
        AppState.config.chief_qualification_required = false;
    }
    
    await saveConfiguration();
    updateModeUI();
    checkFilesReady();
    
    showToast({
        type: 'info',
        title: 'تم تغيير الوضع',
        message: mode === 'doctors_only' ? 'وضع الدكاترة فقط' : 'وضع الدكاترة والموظفين'
    });
}

async function toggleChiefQualification() {
    const checkbox = document.getElementById('chiefQualRequired');
    AppState.config.chief_qualification_required = checkbox.checked;
    await saveConfiguration();
}

function saveAndCloseSettings() {
    saveConfiguration();
    closeSettingsModal();
    showToast({
        type: 'success',
        title: 'تم الحفظ',
        message: 'تم حفظ الإعدادات بنجاح'
    });
}

// ==================== Rooms Manager ====================
function openRoomsManager() {
    closeSettingsModal();
    const modal = document.getElementById('roomsModal');
    modal.classList.add('active');
    renderRoomsManagerList();
}

function closeRoomsModal() {
    const modal = document.getElementById('roomsModal');
    modal.classList.remove('active');
    unlockBodyScroll();
    updateRoomsCount();
}

function renderRoomsManagerList() {
    const container = document.getElementById('roomsManagerList');
    
    if (AppState.rooms.length === 0) {
        container.innerHTML = `
            <div class="periods-list-empty">
                <p>لا توجد قاعات</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = AppState.rooms.map(room => `
        <div class="rooms-manager-item" data-room-id="${room.id}">
            <div class="room-manager-info">
                <span class="room-manager-name">${escapeHtml(room.name)}</span>
                <div class="room-manager-details">
                    <span>السعة: ${room.capacity}</span>
                    <span>المراقبين: ${room.default_monitors}</span>
                </div>
            </div>
            <div class="room-manager-actions">
                <button class="edit-btn" onclick="editRoom(${room.id})" title="تعديل">✏️</button>
                <button class="delete-btn" onclick="deleteRoom(${room.id})" title="حذف">🗑️</button>
            </div>
        </div>
    `).join('');
}

async function addNewRoom() {
    const nameInput = document.getElementById('newRoomName');
    const capacityInput = document.getElementById('newRoomCapacity');
    const monitorsInput = document.getElementById('newRoomMonitors');
    
    const name = nameInput.value.trim();
    const capacity = parseInt(capacityInput.value) || 30;
    const monitors = parseInt(monitorsInput.value) || 1;
    
    if (!name) {
        showToast({ type: 'warning', title: 'تحذير', message: 'يرجى إدخال اسم القاعة' });
        shakeElement(nameInput);
        return;
    }
    
    try {
        const result = await eel.add_room(name, capacity, monitors)();
        
        if (result.success) {
            AppState.rooms.push(result.room);
            AppState.config.rooms = AppState.rooms;
            
            renderRoomsManagerList();
            
            // Clear form
            nameInput.value = '';
            capacityInput.value = '30';
            monitorsInput.value = '1';
            
            showToast({
                type: 'success',
                title: 'تمت الإضافة',
                message: `تمت إضافة ${name} بنجاح`
            });
        }
    } catch (error) {
        console.error('Error adding room:', error);
        showToast({ type: 'error', title: 'خطأ', message: 'حدث خطأ أثناء إضافة القاعة' });
    }
}

async function deleteRoom(roomId) {
    if (!confirm('هل أنت متأكد من حذف هذه القاعة؟')) {
        return;
    }
    
    try {
        const result = await eel.delete_room(roomId)();
        
        if (result.success) {
            AppState.rooms = AppState.rooms.filter(r => r.id !== roomId);
            AppState.config.rooms = AppState.rooms;
            
            renderRoomsManagerList();
            
            showToast({
                type: 'success',
                title: 'تم الحذف',
                message: 'تم حذف القاعة بنجاح'
            });
        }
    } catch (error) {
        console.error('Error deleting room:', error);
        showToast({ type: 'error', title: 'خطأ', message: 'حدث خطأ أثناء حذف القاعة' });
    }
}


function editRoom(roomId) {
    const room = AppState.rooms.find(r => r.id === roomId);
    if (!room) return;
    
    document.getElementById('editRoomId').value = roomId;
    document.getElementById('editRoomName').value = room.name;
    document.getElementById('editRoomCapacity').value = room.capacity;
    document.getElementById('editRoomMonitors').value = room.default_monitors;
    
    const modal = document.getElementById('editRoomModal');
    modal.classList.add('active');
    
    // Ensure the edit modal is above the rooms modal
    modal.style.zIndex = '1100';
}

function closeEditRoomModal() {
    const modal = document.getElementById('editRoomModal');
    modal.classList.remove('active');
}

async function saveRoomEdit() {
    const roomId = parseInt(document.getElementById('editRoomId').value);
    const nameInput = document.getElementById('editRoomName');
    const capacityInput = document.getElementById('editRoomCapacity');
    const monitorsInput = document.getElementById('editRoomMonitors');
    
    const name = nameInput.value.trim();
    const capacity = parseInt(capacityInput.value) || 30;
    const monitors = parseInt(monitorsInput.value) || 1;
    
    if (!name) {
        showToast({ type: 'warning', title: 'تحذير', message: 'يرجى إدخال اسم القاعة' });
        shakeElement(nameInput);
        return;
    }
    
    try {
        const result = await eel.update_room(roomId, name, capacity, monitors)();
        
        if (result.success) {
            const room = AppState.rooms.find(r => r.id === roomId);
            if (room) {
                room.name = name;
                room.capacity = capacity;
                room.default_monitors = monitors;
            }
            AppState.config.rooms = AppState.rooms;
            
            renderRoomsManagerList();
            closeEditRoomModal();
            
            showToast({
                type: 'success',
                title: 'تم التحديث',
                message: 'تم تحديث القاعة بنجاح'
            });
        }
    } catch (error) {
        console.error('Error updating room:', error);
        showToast({ type: 'error', title: 'خطأ', message: 'حدث خطأ أثناء تحديث القاعة' });
    }
}

async function resetRoomsToDefault() {
    if (!confirm('هل أنت متأكد من إعادة القاعات للقيم الافتراضية؟')) {
        return;
    }
    
    try {
        const result = await eel.reset_rooms_to_default()();
        
        if (result.success) {
            AppState.rooms = result.rooms;
            AppState.config.rooms = AppState.rooms;
            
            renderRoomsManagerList();
            
            showToast({
                type: 'success',
                title: 'تمت الإعادة',
                message: 'تمت إعادة القاعات للقيم الافتراضية'
            });
        }
    } catch (error) {
        console.error('Error resetting rooms:', error);
        showToast({ type: 'error', title: 'خطأ', message: 'حدث خطأ أثناء إعادة القاعات' });
    }
}

// ==================== Tab Navigation ====================
function switchTab(tabName) {
    // Update button states
    document.querySelectorAll('.tab-btn').forEach((btn, index) => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
        if (btn.dataset.tab === tabName) {
            updateTabIndicator(index);
        }
    });
    
    // Update content visibility
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.toggle('active', content.id === `tab-${tabName}`);
    });
    
    AppState.currentTab = tabName;
}

// ==================== File Loading ====================
async function selectDoctorsFile() {
    try {
        showLoading('جاري فتح نافذة اختيار الملف...');
        
        const filePath = await eel.open_file_dialog('excel')();
        
        if (!filePath) {
            hideLoading();
            return;
        }
        
        showLoading('جاري تحميل ملف الدكاترة...');
        
        const result = await eel.load_doctors_file(filePath)();
        
        hideLoading();
        
        if (result.success) {
            AppState.doctorsLoaded = true;
            updateDoctorsStatus(result.filename, result.count);
            showToast({
                type: 'success',
                title: 'تم بنجاح',
                message: result.message
            });
            successPulse(document.getElementById('doctorsCard'));
        } else {
            showToast({
                type: 'error',
                title: 'خطأ',
                message: result.message
            });
            shakeElement(document.getElementById('doctorsCard'));
        }
        
        checkFilesReady();
        
    } catch (error) {
        hideLoading();
        console.error('Error loading doctors file:', error);
        showToast({
            type: 'error',
            title: 'خطأ',
            message: 'حدث خطأ أثناء تحميل الملف'
        });
    }
}

async function selectEmployeesFile() {
    try {
        showLoading('جاري فتح نافذة اختيار الملف...');
        
        const filePath = await eel.open_file_dialog('excel')();
        
        if (!filePath) {
            hideLoading();
            return;
        }
        
        showLoading('جاري تحميل ملف الموظفين...');
        
        const result = await eel.load_employees_file(filePath)();
        
        hideLoading();
        
        if (result.success) {
            AppState.employeesLoaded = true;
            updateEmployeesStatus(result.filename, result.count);
            showToast({
                type: 'success',
                title: 'تم بنجاح',
                message: result.message
            });
            successPulse(document.getElementById('employeesCard'));
        } else {
            showToast({
                type: 'error',
                title: 'خطأ',
                message: result.message
            });
            shakeElement(document.getElementById('employeesCard'));
        }
        
        checkFilesReady();
        
    } catch (error) {
        hideLoading();
        console.error('Error loading employees file:', error);
        showToast({
            type: 'error',
            title: 'خطأ',
            message: 'حدث خطأ أثناء تحميل الملف'
        });
    }
}

function updateDoctorsStatus(filename, count) {
    const card = document.getElementById('doctorsCard');
    const status = document.getElementById('doctorsStatus');
    
    card.classList.add('success');
    status.classList.add('success');
    status.innerHTML = `
        <span class="status-icon">✓</span>
        <span class="status-text">${filename} (${count} دكتور)</span>
    `;
}

function updateEmployeesStatus(filename, count) {
    const card = document.getElementById('employeesCard');
    const status = document.getElementById('employeesStatus');
    
    card.classList.add('success');
    status.classList.add('success');
    status.innerHTML = `
        <span class="status-icon">✓</span>
        <span class="status-text">${filename} (${count} موظف)</span>
    `;
}

async function checkFilesLoaded() {
    try {
        const result = await eel.check_files_loaded()();
        AppState.doctorsLoaded = result.doctors_loaded;
        AppState.employeesLoaded = result.employees_loaded;
        checkFilesReady();
    } catch (error) {
        console.error('Error checking files:', error);
    }
}

function checkFilesReady() {
    const generateBtn = document.getElementById('generateBtn');
    const hint = document.getElementById('generateHint');
    const mode = AppState.config.operation_mode;
    
    const periodsReady = AppState.periodsData.some(p => Object.keys(p.rooms || {}).length > 0);
    
    let filesReady;
    if (mode === 'doctors_only') {
        filesReady = AppState.doctorsLoaded;
    } else {
        filesReady = AppState.doctorsLoaded && AppState.employeesLoaded;
    }
    
    if (generateBtn) {
        generateBtn.disabled = !filesReady || !periodsReady;
    }
    
    if (hint) {
        if (!filesReady) {
            if (mode === 'doctors_only') {
                hint.textContent = 'قم بتحميل ملف الدكاترة أولاً';
            } else {
                hint.textContent = 'قم بتحميل ملفات الدكاترة والموظفين أولاً';
            }
            hint.style.color = '';
        } else if (!periodsReady) {
            hint.textContent = 'قم باختيار الفترات والقاعات';
            hint.style.color = '';
        } else {
            hint.textContent = 'جاهز لتوليد الجدول!';
            hint.style.color = 'var(--accent-success)';
        }
    }
    
    updateStatusIndicator();
}

function updateStatusIndicator() {
    const indicator = document.getElementById('statusIndicator');
    if (!indicator) return;
    
    const dot = indicator.querySelector('.status-dot');
    const text = indicator.querySelector('.status-text');
    
    if (AppState.scheduleGenerated) {
        indicator.style.background = 'rgba(16, 185, 129, 0.1)';
        indicator.style.borderColor = 'rgba(16, 185, 129, 0.3)';
        dot.style.background = 'var(--accent-success)';
        text.style.color = 'var(--accent-success)';
        text.textContent = 'الجدول جاهز للتصدير';
    } else if (AppState.doctorsLoaded && (AppState.config.operation_mode === 'doctors_only' || AppState.employeesLoaded)) {
        indicator.style.background = 'rgba(59, 130, 246, 0.1)';
        indicator.style.borderColor = 'rgba(59, 130, 246, 0.3)';
        dot.style.background = 'var(--accent-primary)';
        text.style.color = 'var(--accent-primary)';
        text.textContent = 'البيانات محملة';
    } else {
        indicator.style.background = 'rgba(245, 158, 11, 0.1)';
        indicator.style.borderColor = 'rgba(245, 158, 11, 0.3)';
        dot.style.background = 'var(--accent-warning)';
        text.style.color = 'var(--accent-warning)';
        text.textContent = 'في انتظار البيانات';
    }
}

// ==================== Periods Management ====================
async function loadDefaultPeriods() {
    try {
        const periods = await eel.get_periods()();
        AppState.periodsData = periods.map(p => ({
            name: p.name,
            start: p.start,
            end: p.end,
            rooms: {}
        }));
        console.log('Default periods loaded:', AppState.periodsData.length);
    } catch (error) {
        console.error('Error loading periods:', error);
    }
}

function openPeriodsModal() {
    const modal = document.getElementById('periodsModal');
    modal.classList.add('active');
    lockBodyScroll();
    renderPeriodsList();
}

function closePeriodsModal() {
    const modal = document.getElementById('periodsModal');
    modal.classList.remove('active');
    unlockBodyScroll();
    AppState.selectedPeriodIndex = -1;
    document.getElementById('roomsSection').style.display = 'none';
}

function addPeriod() {
    const nameSelect = document.getElementById('periodName');
    const startInput = document.getElementById('periodStart');
    const endInput = document.getElementById('periodEnd');
    
    const name = nameSelect.value;
    const start = startInput.value;
    const end = endInput.value;
    
    if (!name) {
        showToast({ type: 'warning', title: 'تحذير', message: 'يرجى إدخال اسم الفترة' });
        return;
    }
    
    if (compareTimes(start, end) >= 0) {
        showToast({ type: 'warning', title: 'تحذير', message: 'وقت البداية يجب أن يكون قبل وقت النهاية' });
        return;
    }
    
    AppState.periodsData.push({
        name,
        start,
        end,
        rooms: {}
    });
    
    renderPeriodsList();
    showToast({ type: 'success', title: 'تم', message: 'تمت إضافة الفترة بنجاح' });
}

function removePeriod(index) {
    AppState.periodsData.splice(index, 1);
    if (AppState.selectedPeriodIndex === index) {
        AppState.selectedPeriodIndex = -1;
        document.getElementById('roomsSection').style.display = 'none';
    } else if (AppState.selectedPeriodIndex > index) {
        AppState.selectedPeriodIndex--;
    }
    renderPeriodsList();
}

function selectPeriod(index) {
    AppState.selectedPeriodIndex = index;
    renderPeriodsList();
    renderRoomsGrid();
    
    const roomsSection = document.getElementById('roomsSection');
    roomsSection.style.display = 'block';
    
    const periodName = document.getElementById('currentPeriodName');
    periodName.textContent = AppState.periodsData[index].name;
}

function renderPeriodsList() {
    const container = document.getElementById('periodsList');
    
    if (AppState.periodsData.length === 0) {
        container.innerHTML = `
            <div class="periods-list-empty">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="4" width="18" height="18" rx="2" ry="2"/>
                    <line x1="16" y1="2" x2="16" y2="6"/>
                    <line x1="8" y1="2" x2="8" y2="6"/>
                    <line x1="3" y1="10" x2="21" y2="10"/>
                </svg>
                <p>لا توجد فترات مضافة</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = AppState.periodsData.map((period, index) => {
        const roomsCount = Object.keys(period.rooms || {}).length;
        const isActive = index === AppState.selectedPeriodIndex;
        
        return `
            <div class="period-list-item ${isActive ? 'active' : ''}" onclick="selectPeriod(${index})">
                <div>
                    <span class="period-name">${escapeHtml(period.name)}</span>
                    <span class="period-time">${period.start} - ${period.end}</span>
                </div>
                <span class="rooms-badge ${roomsCount > 0 ? 'has-rooms' : ''}">
                    ${roomsCount} قاعة
                </span>
                <button class="delete-btn" onclick="event.stopPropagation(); removePeriod(${index})">🗑️</button>
            </div>
        `;
    }).join('');
}

function renderRoomsGrid() {
    const container = document.getElementById('roomsGrid');
    const period = AppState.periodsData[AppState.selectedPeriodIndex];
    
    if (!period) return;
    
    container.innerHTML = AppState.rooms.map(room => {
        const isSelected = period.rooms && period.rooms[room.id];
        const monitorsCount = isSelected ? period.rooms[room.id] : room.default_monitors;
        
        return `
            <div class="room-item ${isSelected ? 'selected' : ''}" data-room-id="${room.id}">
                <input type="checkbox" 
                       class="room-checkbox" 
                       id="room-${room.id}" 
                       ${isSelected ? 'checked' : ''}
                       onchange="toggleRoom(${room.id}, this.checked)">
                <div class="room-info">
                    <div class="room-name">${escapeHtml(room.name)}</div>
                    <div class="room-capacity">سعة: ${room.capacity}</div>
                </div>
                <div class="room-monitors">
                    <label>مراقبين:</label>
                    <input type="number" 
                           class="monitors-input" 
                           id="monitors-${room.id}"
                           min="1" 
                           max="4" 
                           value="${monitorsCount}"
                           ${!isSelected ? 'disabled' : ''}
                           onchange="updateMonitors(${room.id}, this.value)">
                </div>
            </div>
        `;
    }).join('');
}

function toggleRoom(roomId, isChecked) {
    const period = AppState.periodsData[AppState.selectedPeriodIndex];
    if (!period) return;
    
    const room = AppState.rooms.find(r => r.id === roomId);
    const monitorsInput = document.getElementById(`monitors-${roomId}`);
    const roomItem = document.querySelector(`[data-room-id="${roomId}"]`);
    
    if (isChecked) {
        period.rooms[roomId] = parseInt(monitorsInput.value) || room.default_monitors;
        monitorsInput.disabled = false;
        roomItem.classList.add('selected');
    } else {
        delete period.rooms[roomId];
        monitorsInput.disabled = true;
        roomItem.classList.remove('selected');
    }
    
    renderPeriodsList();
}

function updateMonitors(roomId, value) {
    const period = AppState.periodsData[AppState.selectedPeriodIndex];
    if (!period || !period.rooms[roomId]) return;
    
    period.rooms[roomId] = parseInt(value) || 1;
}

function saveRoomSelection() {
    const period = AppState.periodsData[AppState.selectedPeriodIndex];
    if (!period) return;
    
    const roomsCount = Object.keys(period.rooms || {}).length;
    
    showToast({
        type: 'success',
        title: 'تم الحفظ',
        message: `تم تثبيت ${roomsCount} قاعة للفترة: ${period.name}`
    });
    
    renderPeriodsList();
}

function confirmPeriods() {
    // Validate that at least one period has rooms
    const hasRooms = AppState.periodsData.some(p => Object.keys(p.rooms || {}).length > 0);
    
    if (!hasRooms) {
        showToast({
            type: 'warning',
            title: 'تحذير',
            message: 'يجب اختيار قاعات لفترة واحدة على الأقل'
        });
        return;
    }
    
    closePeriodsModal();
    updatePeriodsSummary();
    checkFilesReady();
    
    showToast({
        type: 'success',
        title: 'تم',
        message: 'تم حفظ الفترات والقاعات بنجاح'
    });
}

function updatePeriodsSummary() {
    const container = document.getElementById('periodsSummary');
    const periodsWithRooms = AppState.periodsData.filter(p => Object.keys(p.rooms || {}).length > 0);
    
    if (periodsWithRooms.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <span class="empty-icon">📋</span>
                <p>لم يتم اختيار فترات بعد</p>
                <small>اضغط على "إدارة الفترات والقاعات" للبدء</small>
            </div>
        `;
        return;
    }
    
    container.innerHTML = periodsWithRooms.map(period => {
        const roomsCount = Object.keys(period.rooms || {}).length;
        return `
            <div class="period-card">
                <div class="period-info">
                    <h4>${escapeHtml(period.name)}</h4>
                    <span>${period.start} - ${period.end}</span>
                </div>
                <span class="period-rooms-count">${roomsCount} قاعة</span>
            </div>
        `;
    }).join('');
}

// ==================== Schedule Generation ====================
async function generateSchedule() {
    const dateInput = document.getElementById('scheduleDate');
    const date = dateInput.value;
    
    if (!date) {
        showToast({ type: 'warning', title: 'تحذير', message: 'يرجى اختيار التاريخ' });
        return;
    }
    
    // Filter periods with rooms
    const periodsWithRooms = AppState.periodsData.filter(p => Object.keys(p.rooms || {}).length > 0);
    
    if (periodsWithRooms.length === 0) {
        showToast({ type: 'warning', title: 'تحذير', message: 'يجب اختيار قاعات للفترات' });
        return;
    }
    
    try {
        showLoading('جاري توليد الجدول...');
        
        const result = await eel.generate_schedule(date, periodsWithRooms)();
        
        hideLoading();
        
        if (result.success) {
            AppState.scheduleGenerated = true;
            
            const hasShortage = result.missing_count > 0;
            
            showToast({
                type: hasShortage ? 'warning' : 'success',
                title: hasShortage ? 'الجدول فيه نقص!' : 'تم بنجاح!',
                message: hasShortage
                    ? `${result.missing_count} خانة بدون تعيين. التفاصيل في تبويب التصدير`
                    : result.message
            });
            
            // Update export tab
            updateExportStatus(true, result.periods_count, result.total_assignments);
            showShortages(result.shortages, result.missing_count);
            
            // Enable export button
            document.getElementById('exportBtn').disabled = false;
            
            // Update status indicator
            updateStatusIndicator();
            
            // Create celebration effect
            if (!hasShortage) {
                const btn = document.getElementById('generateBtn');
                const rect = btn.getBoundingClientRect();
                createConfetti(rect.left + rect.width / 2, rect.top + rect.height / 2);
            }
            
            // Auto switch to export tab after delay
            setTimeout(() => switchTab('export'), 1500);
            
        } else {
            showToast({
                type: 'error',
                title: 'خطأ',
                message: result.message
            });
            shakeElement(document.getElementById('generateBtn'));
        }
        
    } catch (error) {
        hideLoading();
        console.error('Error generating schedule:', error);
        showToast({
            type: 'error',
            title: 'خطأ',
            message: 'حدث خطأ أثناء توليد الجدول'
        });
    }
}

function showShortages(shortages = [], missingCount = 0) {
    const box = document.getElementById('shortageBox');
    box.hidden = missingCount === 0;
    document.getElementById('shortageTitle').textContent = `⚠️ ${missingCount} خانة بدون تعيين`;
    document.getElementById('shortageList').innerHTML =
        shortages.map(line => `<li>${escapeHtml(line)}</li>`).join('');
}

function updateExportStatus(ready, periodsCount = 0, assignmentsCount = 0) {
    const statusContainer = document.getElementById('exportStatus');
    const icon = statusContainer.querySelector('.export-icon');
    const title = document.getElementById('exportTitle');
    const description = document.getElementById('exportDescription');
    const modeText = AppState.config.operation_mode === 'doctors_only' ? '(دكاترة فقط)' : '(دكاترة وموظفين)';
    
    if (ready) {
        icon.classList.remove('pending');
        icon.classList.add('ready');
        icon.innerHTML = `
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
                <polyline points="22 4 12 14.01 9 11.01"/>
            </svg>
        `;
        title.textContent = 'الجدول جاهز للتصدير!';
        title.style.color = 'var(--accent-success)';
        description.textContent = `${periodsCount} فترة - ${assignmentsCount} تعيين ${modeText}`;
        
        scalePop(statusContainer);
    } else {
        icon.classList.add('pending');
        icon.classList.remove('ready');
        title.textContent = 'في انتظار توليد الجدول';
        title.style.color = '';
        description.textContent = 'قم بتوليد الجدول أولاً من التبويب السابق';
    }
}

// ==================== Export ====================
async function exportSchedule() {
    try {
        showLoading('جاري فتح نافذة الحفظ...');
        
        const filePath = await eel.open_file_dialog('save_excel')();
        
        if (!filePath) {
            hideLoading();
            return;
        }
        
        showLoading('جاري تصدير الجدول...');
        
        const result = await eel.export_schedule(filePath)();
        
        hideLoading();
        
        if (result.success) {
            // Hide export status, show success animation
            document.getElementById('exportStatus').style.display = 'none';
            const successContainer = document.getElementById('successContainer');
            successContainer.style.display = 'block';
            document.getElementById('exportedFileName').textContent = result.filename;
            
            // Create celebration
            const btn = document.getElementById('exportBtn');
            const rect = btn.getBoundingClientRect();
            createConfetti(rect.left + rect.width / 2, rect.top);
            
            showToast({
                type: 'success',
                title: 'تم التصدير بنجاح!',
                message: result.message
            });
            
        } else {
            showToast({
                type: 'error',
                title: 'خطأ',
                message: result.message
            });
        }
        
    } catch (error) {
        hideLoading();
        console.error('Error exporting schedule:', error);
        showToast({
            type: 'error',
            title: 'خطأ',
            message: 'حدث خطأ أثناء التصدير'
        });
    }
}

// ==================== Keyboard Shortcuts ====================
document.addEventListener('keydown', (e) => {
    // Close modal on Escape
    if (e.key === 'Escape') {
        const settingsModal = document.getElementById('settingsModal');
        const roomsModal = document.getElementById('roomsModal');
        const periodsModal = document.getElementById('periodsModal');
        
        if (settingsModal.classList.contains('active')) {
            closeSettingsModal();
        } else if (roomsModal.classList.contains('active')) {
            closeRoomsModal();
        } else if (periodsModal.classList.contains('active')) {
            closePeriodsModal();
        }
    }
    
    // Tab shortcuts (Ctrl/Cmd + 1/2/3)
    if ((e.ctrlKey || e.metaKey) && ['1', '2', '3'].includes(e.key)) {
        e.preventDefault();
        const tabs = ['data', 'schedule', 'export'];
        switchTab(tabs[parseInt(e.key) - 1]);
    }
});

// Close modal when clicking overlay
document.getElementById('periodsModal')?.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal-overlay')) {
        closePeriodsModal();
    }
});

document.getElementById('settingsModal')?.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal-overlay')) {
        closeSettingsModal();
    }
});

document.getElementById('roomsModal')?.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal-overlay')) {
        closeRoomsModal();
    }
});
