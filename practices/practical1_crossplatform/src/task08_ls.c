#define _DEFAULT_SOURCE
#define _POSIX_C_SOURCE 200809L

#include <dirent.h>
#include <errno.h>
#include <unistd.h>
#include <grp.h>
#include <pwd.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <time.h>

static void print_permissions(mode_t mode)
{
    char permissions[11] = "----------";

    if (S_ISDIR(mode)) {
        permissions[0] = 'd';
    } else if (S_ISLNK(mode)) {
        permissions[0] = 'l';
    } else if (S_ISCHR(mode)) {
        permissions[0] = 'c';
    } else if (S_ISBLK(mode)) {
        permissions[0] = 'b';
    } else if (S_ISFIFO(mode)) {
        permissions[0] = 'p';
    } else if (S_ISSOCK(mode)) {
        permissions[0] = 's';
    }

    if ((mode & S_IRUSR) != 0) permissions[1] = 'r';
    if ((mode & S_IWUSR) != 0) permissions[2] = 'w';
    if ((mode & S_IXUSR) != 0) permissions[3] = 'x';
    if ((mode & S_IRGRP) != 0) permissions[4] = 'r';
    if ((mode & S_IWGRP) != 0) permissions[5] = 'w';
    if ((mode & S_IXGRP) != 0) permissions[6] = 'x';
    if ((mode & S_IROTH) != 0) permissions[7] = 'r';
    if ((mode & S_IWOTH) != 0) permissions[8] = 'w';
    if ((mode & S_IXOTH) != 0) permissions[9] = 'x';

    if ((mode & S_ISUID) != 0) permissions[3] = (permissions[3] == 'x') ? 's' : 'S';
    if ((mode & S_ISGID) != 0) permissions[6] = (permissions[6] == 'x') ? 's' : 'S';
    if ((mode & S_ISVTX) != 0) permissions[9] = (permissions[9] == 'x') ? 't' : 'T';

    printf("%s", permissions);
}

static void print_long_entry(const char *directory, const char *name)
{
    char full_path[4096];
    struct stat info;
    struct passwd *owner;
    struct group *group;
    struct tm *modified_time;
    char time_buffer[32];
    int written;

    written = snprintf(full_path, sizeof(full_path), "%s/%s", directory, name);
    if (written < 0 || (size_t)written >= sizeof(full_path)) {
        fprintf(stderr, "Path is too long: %s/%s\n", directory, name);
        return;
    }

    if (lstat(full_path, &info) != 0) {
        perror(full_path);
        return;
    }

    owner = getpwuid(info.st_uid);
    group = getgrgid(info.st_gid);
    modified_time = localtime(&info.st_mtime);

    if (modified_time == NULL ||
        strftime(time_buffer, sizeof(time_buffer), "%b %e %H:%M", modified_time) == 0U) {
        (void)snprintf(time_buffer, sizeof(time_buffer), "unknown time");
    }

    print_permissions(info.st_mode);
    printf(" %3lu %-8s %-8s %10lld %s %s\n",
           (unsigned long)info.st_nlink,
           owner != NULL ? owner->pw_name : "?",
           group != NULL ? group->gr_name : "?",
           (long long)info.st_size,
           time_buffer,
           name);
}

static int list_directory(const char *path, int long_format)
{
    DIR *directory = opendir(path);
    struct dirent *entry;

    if (directory == NULL) {
        perror(path);
        return 1;
    }

    errno = 0;
    while ((entry = readdir(directory)) != NULL) {
        if (entry->d_name[0] == '.') {
            continue;
        }

        if (long_format) {
            print_long_entry(path, entry->d_name);
        } else {
            printf("%s\n", entry->d_name);
        }
        errno = 0;
    }

    if (errno != 0) {
        perror("readdir");
        (void)closedir(directory);
        return 1;
    }

    if (closedir(directory) != 0) {
        perror("closedir");
        return 1;
    }

    return 0;
}

int main(int argc, char **argv)
{
    int option;
    int long_format = 0;
    const char *path = ".";

    while ((option = getopt(argc, argv, "l")) != -1) {
        if (option == 'l') {
            long_format = 1;
        } else {
            fprintf(stderr, "Usage: %s [-l] [directory]\n", argv[0]);
            return 2;
        }
    }

    if (optind < argc) {
        path = argv[optind];
        ++optind;
    }

    if (optind < argc) {
        fprintf(stderr, "Usage: %s [-l] [directory]\n", argv[0]);
        return 2;
    }

    return list_directory(path, long_format);
}
