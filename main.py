import os
import sys
from analyzer import analyze_project
from agents import run_agent_workflow
from git_utils import is_github_url, clone_repository, cleanup_clone
from dotenv import load_dotenv

load_dotenv()

class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header():
    print(f"\n{Colors.CYAN}{'=' * 70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}readme maker{Colors.RESET}")
    print(f"{Colors.CYAN}{'=' * 70}{Colors.RESET}")

def print_success(msg):
    print(f"{Colors.GREEN}{msg}{Colors.RESET}")

def print_error(msg):
    print(f"{Colors.RED}{msg}{Colors.RESET}")

def print_info(msg):
    print(f"{Colors.YELLOW}{msg}{Colors.RESET}")

def save_readme(content, path):
    f = open(os.path.join(path, 'README.md'), 'w', encoding='utf-8')
    f.write(content)
    f.close()

def main():
    print_header()
    
    if len(sys.argv) > 1:
        user_input = sys.argv[1]
    else:
        print("\nenter a github url or a folder path:")
        user_input = input(f"{Colors.CYAN}> {Colors.RESET}").strip()
        
        if not user_input:
            print_error("nothing given")
            return
    
    cloned = False
    temp_path = None
    
    try:
        if is_github_url(user_input):
            print_info("\ncloning repo...")
            print(f"{Colors.CYAN}{'-' * 70}{Colors.RESET}")
            temp_path = clone_repository(user_input)
            project_path = temp_path
            cloned = True
        else:
            project_path = os.path.abspath(user_input)
            
            if not os.path.exists(project_path):
                print_error("path not found")
                return
            
            if not os.path.isdir(project_path):
                print_error("not a directory")
                return
        
        print_info(f"\nlooking at: {os.path.basename(project_path)}")
        print(f"{Colors.CYAN}{'-' * 70}{Colors.RESET}")
        
        try:
            info = analyze_project(project_path)
        except Exception as e:
            print_error(f"analysis failed: {str(e)}")
            return
        
        if info['code_files'] == 0:
            print_error("no code files found")
            return
        
        print(f"{Colors.BOLD}files:{Colors.RESET} {info['total_files']}")
        print(f"{Colors.BOLD}code files:{Colors.RESET} {info['code_files']}")
        print(f"{Colors.BOLD}languages:{Colors.RESET} {', '.join(info['languages'])}")
        
        readme_content = run_agent_workflow(info, info['files'])
        
        if readme_content and len(readme_content) > 100:
            output_path = os.path.join(project_path, "README.md")
            
            if os.path.exists(output_path):
                print_info(f"\nREADME.md already exists")
                try:
                    backup = input("make a backup? (y/n): ").strip().lower()
                    if backup == 'y':
                        try:
                            os.rename(output_path, output_path + ".backup")
                            print_success("backup made")
                        except Exception as e:
                            print_error(f"backup failed: {str(e)}")
                            return
                except (EOFError, KeyboardInterrupt):
                    print("\nskipping backup")
            
            try:
                save_readme(readme_content, project_path)
                print(f"\n{Colors.GREEN}{'=' * 70}{Colors.RESET}")
                print(f"{Colors.BOLD}{Colors.GREEN}done{Colors.RESET}")
                print(f"{Colors.GREEN}{'=' * 70}{Colors.RESET}")
                print(f"\n{Colors.BOLD}location:{Colors.RESET} {output_path}")
                print(f"{Colors.BOLD}size:{Colors.RESET} {len(readme_content)} chars")
            except Exception as e:
                print_error(f"save error: {str(e)}")
        else:
            print_error("couldn't make it")
    
    except KeyboardInterrupt:
        print_error("\n\ncancelled")
    except Exception as e:
        print_error(f"\nerror: {str(e)}")
    finally:
        if cloned and temp_path:
            try:
                should_cleanup = True
                try:
                    response = input("\nDelete cloned files? (y/n): ").strip().lower()
                    should_cleanup = response == 'y'
                except (EOFError, KeyboardInterrupt):
                    should_cleanup = True
                
                if should_cleanup:
                    cleanup_clone(temp_path)
            except:
                pass

if __name__ == "__main__":
    main()
