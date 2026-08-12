// ================= SEARCH =================

const searchBox = document.getElementById("searchBox");

if (searchBox) {

    searchBox.addEventListener("keyup", function () {

        const searchText = this.value.toLowerCase();

        const rows = document.querySelectorAll(
            "#studentTable tr"
        );

        rows.forEach(function (row) {

            const rowText = row.textContent.toLowerCase();

            if (rowText.includes(searchText)) {
                row.style.display = "";
            } else {
                row.style.display = "none";
            }

        });

    });

}


// ================= DELETE CONFIRMATION =================

function confirmDelete() {

    return confirm(
        "Are you sure you want to delete this student?"
    );

}


// ================= EDIT STUDENT =================

function editStudent(
    id,
    name,
    rollNo,
    course,
    year,
    email
) {

    document.getElementById("editModal").style.display = "flex";

    document.getElementById("editName").value = name;

    document.getElementById("editRoll").value = rollNo;

    document.getElementById("editCourse").value = course;

    document.getElementById("editYear").value = year;

    document.getElementById("editEmail").value = email;

    document.getElementById("editForm").action =
        "/edit_student/" + id;
}


// ================= CLOSE EDIT =================

function closeEditModal() {

    document.getElementById("editModal").style.display = "none";

}


// ================= CLOSE MODAL WHEN CLICKING OUTSIDE =================

window.addEventListener("click", function(event) {

    const modal = document.getElementById("editModal");

    if (event.target === modal) {

        closeEditModal();

    }

});