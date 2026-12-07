const taskForm = document.getElementById("task-form");
const tasksList = document.getElementById("tasks-list");

const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const deadlineInput = document.getElementById("deadline");
const priorityInput = document.getElementById("priority");
const statusInput = document.getElementById("status");

const taskIdInput = document.getElementById("task-id");

const searchInput = document.getElementById("search");
const filterStatus = document.getElementById("filter-status");
const filterPriority = document.getElementById("filter-priority");

const formTitle = document.getElementById("form-title");
const submitButton = document.getElementById("submit-button");
const cancelButton = document.getElementById("cancel-button");




async function loadTasks() {

    const params = new URLSearchParams();

    if (filterStatus.value) {
        params.append("status", filterStatus.value);
    }

    if (filterPriority.value) {
        params.append("priority", filterPriority.value);
    }

    if (searchInput.value.trim()) {
        params.append("search", searchInput.value.trim());
    }

    try {

        const response = await fetch(
            `/api/tasks?${params.toString()}`
        );

        if (!response.ok) {
            throw new Error("Ошибка загрузки задач");
        }

        const tasks = await response.json();

        renderTasks(tasks);

    } catch (error) {

        tasksList.textContent =
            "Не удалось загрузить задачи. Проверьте работу сервера.";

        console.error(error);
    }
}


function renderTasks(tasks) {

    tasksList.innerHTML = "";

    if (tasks.length === 0) {

        const message = document.createElement("p");

        message.className = "empty-message";
        message.textContent = "Задачи не найдены";

        tasksList.appendChild(message);

        return;
    }

    tasks.forEach(task => {

        const card = document.createElement("div");

        card.className = "task-card";

        if (
            task.deadline < getToday() &&
            task.status !== "Выполнена"
        ) {
            card.classList.add("overdue");
        }

        if (task.status === "Выполнена") {
            card.classList.add("completed");
        }


        const heading = document.createElement("h3");
        heading.textContent = task.title;


        const description = document.createElement("p");

        description.textContent =
            task.description || "Описание отсутствует";


        const deadline = document.createElement("p");

        deadline.className = "task-info";
        deadline.textContent =
            "Срок выполнения: " + task.deadline;


        const priority = document.createElement("p");

        priority.className = "task-info";
        priority.textContent =
            "Приоритет: " + task.priority;


        const status = document.createElement("span");

        status.className = "status";
        status.textContent = task.status;


        const actions = document.createElement("div");

        actions.className = "task-actions";


        const editButton = document.createElement("button");

        editButton.textContent = "Редактировать";
        editButton.className = "edit-button";

        editButton.addEventListener("click", () => {
            editTask(task);
        });


        const deleteButton = document.createElement("button");

        deleteButton.textContent = "Удалить";
        deleteButton.className = "delete-button";

        deleteButton.addEventListener("click", () => {
            deleteTask(task.id);
        });


        actions.appendChild(editButton);
        actions.appendChild(deleteButton);

        card.appendChild(heading);
        card.appendChild(description);
        card.appendChild(deadline);
        card.appendChild(priority);
        card.appendChild(status);
        card.appendChild(actions);

        tasksList.appendChild(card);

    });
}


function getToday() {

    const today = new Date();

    const localDate = new Date(
        today.getTime() -
        today.getTimezoneOffset() * 60000
    );

    return localDate.toISOString().split("T")[0];
}


taskForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    if (!taskForm.reportValidity()) {
        return;
    }

    const title = titleInput.value.trim();

    if (!title) {
        alert("Введите название задачи");
        return;
    }

    if (deadlineInput.value < getToday()) {
        alert("Срок выполнения не может быть в прошлом");
        return;
    }


    const taskData = {

        title: title,

        description: descriptionInput.value.trim(),

        deadline: deadlineInput.value,

        priority: priorityInput.value,

        status: statusInput.value

    };


    const taskId = taskIdInput.value;

    const url = taskId
        ? `/api/tasks/${taskId}`
        : "/api/tasks";

    const method = taskId ? "PUT" : "POST";


    try {

        const response = await fetch(url, {

            method: method,

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(taskData)

        });


        const result = await response.json();

        if (!response.ok) {

            const errorMessage =
                typeof result.detail === "string"
                    ? result.detail
                    : "Проверьте правильность введённых данных";

            throw new Error(errorMessage);
        }


        alert(result.message);

        resetForm();

        loadTasks();

    } catch (error) {

        alert("Ошибка: " + error.message);

    }

});


function editTask(task) {

    taskIdInput.value = task.id;

    titleInput.value = task.title;

    descriptionInput.value = task.description || "";

    deadlineInput.value = task.deadline;

    priorityInput.value = task.priority;

    statusInput.value = task.status;


    formTitle.textContent = "Редактирование задачи";

    submitButton.textContent = "Сохранить изменения";

    cancelButton.hidden = false;


    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

}


function resetForm() {

    taskForm.reset();

    taskIdInput.value = "";

    formTitle.textContent = "Создать новую задачу";

    submitButton.textContent = "Добавить задачу";

    cancelButton.hidden = true;

}

cancelButton.addEventListener("click", resetForm);


async function deleteTask(id) {

    const confirmed = confirm(
        "Вы действительно хотите удалить эту задачу?"
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(
            `/api/tasks/${id}`,
            {
                method: "DELETE"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Ошибка удаления");
        }

        alert(result.message);

        loadTasks();

    } catch (error) {

        alert(error.message);

    }
}


filterStatus.addEventListener("change", loadTasks);
filterPriority.addEventListener("change", loadTasks);
searchInput.addEventListener("input", loadTasks);


loadTasks();

